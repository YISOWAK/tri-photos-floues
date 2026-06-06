# 📸 Tri de photos floues

Outil en ligne de commande pour trier automatiquement un lot de photos en
**nettes** et **floues**. Conçu au départ pour trier les photos de chantier
d'une entreprise de bâtiment (beaucoup de photos, beaucoup de floues).

## Comment ça marche ?

On calcule un **score de netteté** pour chaque photo grâce à la
**variance du Laplacien** :

- Une photo **nette** a des **contours francs** → variance **élevée**
- Une photo **floue** a des contours **mous** → variance **faible**

Le Laplacien est un filtre qui détecte les changements brusques de luminosité
(les contours). On mesure ensuite à quel point son résultat « bouge » (la
variance). Chaque photo reçoit donc un nombre : plus il est grand, plus la
photo est nette.

On compare ce score à un **seuil** : en dessous = floue, au-dessus = nette.

> ⚠️ Le bon seuil **dépend de tes photos** (appareil, lumière, type de scène).
> Commence toujours par le **mode rapport** pour le calibrer (voir plus bas).

## Installation

```bash
# (optionnel mais conseillé) créer un environnement isolé
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Mac/Linux

pip install -r requirements.txt
```

## Utilisation

### 1. Tester sans vraies photos

```bash
python generer_exemples.py          # crée 6 images (3 nettes, 3 floues)
python trier_photos.py exemples     # les trie
```

### 2. Calibrer le seuil sur tes vraies photos (mode rapport)

Ça ne copie rien, ça génère juste un fichier `rapport_nettete.csv` avec le
score de chaque photo. Ouvre-le dans Excel, regarde les scores des photos que
TU trouves floues vs nettes, et choisis un seuil entre les deux.

```bash
python trier_photos.py "C:\chemin\vers\photos" --rapport
```

### 3. Trier pour de vrai

```bash
python trier_photos.py "C:\chemin\vers\photos" --seuil 120
```

Les photos sont **copiées** (les originaux ne sont jamais touchés) dans :

```
<dossier>/_tri/nettes/
<dossier>/_tri/floues/
```

### Options

| Option        | Rôle                                                    |
|---------------|---------------------------------------------------------|
| `--seuil N`   | Score en dessous duquel une photo est jugée floue       |
| `--sortie D`  | Dossier de sortie (défaut : `<dossier>/_tri`)           |
| `--recursif`  | Analyser aussi les sous-dossiers                        |
| `--rapport`   | Ne rien copier, juste générer le CSV des scores         |

## Pistes d'amélioration (plus tard)

- Support des photos iPhone **HEIC** (via `pillow-heif`)
- Petite interface graphique (glisser-déposer un dossier)
- Détection des doublons / photos quasi identiques
- Barre de progression sur les gros lots
