"""
Genere des photos d'exemple (nettes ET floues) pour tester le tri
SANS avoir besoin des vraies photos.

Ca cree un dossier 'exemples/' avec quelques images : des versions nettes
et leurs versions floutees artificiellement. Pratique pour voir la mecanique
tourner avant de recevoir les photos du chantier.
"""

from pathlib import Path

import cv2
import numpy as np


def image_test(numero: int):
    """Cree une image nette avec des formes et du texte (plein de contours francs)."""
    img = np.full((600, 800, 3), 240, dtype=np.uint8)  # fond gris clair

    # Quelques rectangles et lignes facon "plan de batiment"
    cv2.rectangle(img, (50, 50), (750, 550), (40, 40, 40), 3)
    cv2.rectangle(img, (100, 120), (350, 400), (90, 90, 90), 2)
    cv2.line(img, (100, 260), (350, 260), (90, 90, 90), 2)
    cv2.line(img, (400, 120), (700, 500), (60, 60, 200), 2)
    cv2.circle(img, (550, 200), 60, (200, 120, 40), 2)
    cv2.putText(img, f"Chantier {numero}", (120, 480),
                cv2.FONT_HERSHEY_SIMPLEX, 1.2, (10, 10, 10), 2)
    return img


def main():
    dossier = Path(__file__).parent / "exemples"
    dossier.mkdir(exist_ok=True)

    for i in range(1, 4):
        nette = image_test(i)
        cv2.imwrite(str(dossier / f"photo_{i}_nette.jpg"), nette)

        # Version floue : flou gaussien (simule un bouge / mauvaise mise au point)
        floue = cv2.GaussianBlur(nette, (0, 0), sigmaX=6)
        cv2.imwrite(str(dossier / f"photo_{i}_floue.jpg"), floue)

    print(f"6 images d'exemple creees dans : {dossier}")
    print("Teste le tri avec :")
    print('  python trier_photos.py "exemples"')


if __name__ == "__main__":
    main()
