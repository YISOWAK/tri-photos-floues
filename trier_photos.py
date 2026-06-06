"""
Tri automatique de photos floues / nettes.

Principe : on calcule un "score de nettete" pour chaque photo en mesurant
la variance du Laplacien (un filtre qui detecte les contours).
  - Photo nette  -> contours francs -> variance ELEVEE
  - Photo floue  -> contours mous   -> variance FAIBLE

On compare ce score a un SEUIL pour decider si la photo est floue ou nette.
Le bon seuil depend de tes photos : utilise le mode --rapport pour le calibrer.
"""

import argparse
import csv
import shutil
import sys
from pathlib import Path

import cv2
import numpy as np

# Extensions d'images qu'on sait lire
EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}


def lire_image(chemin: Path):
    """Lit une image, meme si le chemin contient des accents (probleme classique
    de cv2.imread sur Windows). On passe par np.fromfile + cv2.imdecode."""
    try:
        data = np.fromfile(str(chemin), dtype=np.uint8)
        if data.size == 0:
            return None
        return cv2.imdecode(data, cv2.IMREAD_COLOR)
    except Exception:
        return None


def score_nettete(image, taille_cible: int = 1000) -> float:
    """Renvoie le score de nettete d'une image (variance du Laplacien).

    On redimensionne d'abord a une taille fixe : sinon une grande photo aurait
    mecaniquement un score different d'une petite, et le seuil ne voudrait
    plus rien dire d'une photo a l'autre."""
    gris = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    h, w = gris.shape
    cote_max = max(h, w)
    if cote_max > taille_cible:
        echelle = taille_cible / cote_max
        gris = cv2.resize(gris, (int(w * echelle), int(h * echelle)),
                          interpolation=cv2.INTER_AREA)

    return float(cv2.Laplacian(gris, cv2.CV_64F).var())


def lister_photos(dossier: Path, recursif: bool):
    """Renvoie la liste des fichiers images du dossier."""
    motif = "**/*" if recursif else "*"
    return sorted(
        p for p in dossier.glob(motif)
        if p.is_file() and p.suffix.lower() in EXTENSIONS
    )


def main():
    parseur = argparse.ArgumentParser(
        description="Trie les photos en 'nettes' et 'floues'.")
    parseur.add_argument("dossier", type=Path,
                         help="Dossier contenant les photos a analyser")
    parseur.add_argument("--sortie", type=Path, default=None,
                         help="Dossier de sortie (defaut: <dossier>/_tri)")
    parseur.add_argument("--seuil", type=float, default=100.0,
                         help="En dessous = floue. Defaut: 100 (a calibrer !)")
    parseur.add_argument("--recursif", action="store_true",
                         help="Analyser aussi les sous-dossiers")
    parseur.add_argument("--rapport", action="store_true",
                         help="Ne copie rien : genere juste un rapport CSV des scores")
    args = parseur.parse_args()

    if not args.dossier.is_dir():
        sys.exit(f"Erreur : le dossier '{args.dossier}' n'existe pas.")

    photos = lister_photos(args.dossier, args.recursif)
    if not photos:
        sys.exit(f"Aucune photo trouvee dans '{args.dossier}'.")

    print(f"{len(photos)} photo(s) trouvee(s). Analyse en cours...\n")

    sortie = args.sortie or (args.dossier / "_tri")
    if not args.rapport:
        (sortie / "nettes").mkdir(parents=True, exist_ok=True)
        (sortie / "floues").mkdir(parents=True, exist_ok=True)

    resultats = []
    nb_floues = 0
    for photo in photos:
        image = lire_image(photo)
        if image is None:
            print(f"  [ignoree, illisible] {photo.name}")
            continue

        score = score_nettete(image)
        floue = score < args.seuil
        if floue:
            nb_floues += 1
        resultats.append((photo, score, floue))

        etat = "FLOUE" if floue else "nette"
        print(f"  {score:8.1f}  {etat:5}  {photo.name}")

        if not args.rapport:
            cible = sortie / ("floues" if floue else "nettes") / photo.name
            shutil.copy2(photo, cible)

    # Rapport CSV : utile pour calibrer le seuil sur tes vraies photos
    chemin_csv = (args.sortie or args.dossier) / "rapport_nettete.csv"
    with open(chemin_csv, "w", newline="", encoding="utf-8-sig") as f:
        ecrivain = csv.writer(f)
        ecrivain.writerow(["fichier", "score_nettete", "floue"])
        for photo, score, floue in resultats:
            ecrivain.writerow([str(photo), f"{score:.1f}", "oui" if floue else "non"])

    print(f"\nTermine : {len(resultats)} analysees, "
          f"{nb_floues} floues, {len(resultats) - nb_floues} nettes.")
    print(f"Rapport CSV : {chemin_csv}")
    if not args.rapport:
        print(f"Photos copiees dans : {sortie}")


if __name__ == "__main__":
    main()
