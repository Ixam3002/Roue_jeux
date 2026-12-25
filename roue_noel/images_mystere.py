"""Mini-jeu Image floue : choix de l'image et calcul du flou (sans affichage)."""

from pathlib import Path

from PIL import Image, ImageFilter, ImageOps

from roue_noel.chemins import IMAGES

DOSSIER_IMAGES = IMAGES
EXTENSIONS = (".jpg", ".jpeg", ".png", ".bmp", ".gif", ".webp")

DUREE = 30                  # secondes
# Force du flou, en proportion du plus grand côté de l'image.
# Augmentez FLOU_FIN pour que l'image reste plus difficile à la fin.
FLOU_DEBUT = 0.09
FLOU_FIN = 0.015


def lister_images(dossier=DOSSIER_IMAGES):
    if not dossier.is_dir():
        return []
    return sorted(f for f in dossier.rglob("*")             # sous-dossiers compris (image/internet/)
                  if f.is_file() and f.suffix.lower() in EXTENSIONS
                  and not f.name.startswith("."))


def choisir_image(images, historique, dossier=DOSSIER_IMAGES):
    """Une image pas encore vue (mémorisé d'une partie à l'autre) ; quand tout a été vu, on recommence."""
    par_nom = {str(f.relative_to(dossier)): f for f in images}
    return par_nom[historique.tirer("images", list(par_nom))]


def nom_reponse(fichier):
    return " ".join(Path(fichier).stem.replace("_", " ").split())


def preparer(fichier, largeur, hauteur):
    """Charge l'image, la remet à l'endroit et l'ajuste à la place disponible."""
    with Image.open(fichier) as source:
        image = ImageOps.exif_transpose(source).convert("RGBA")
    fond = Image.new("RGBA", image.size, "#FFFFFF")     # transparence sur blanc
    fond.alpha_composite(image)
    return ImageOps.contain(fond.convert("RGB"), (largeur, hauteur), Image.LANCZOS)


def flouter(image, progression):
    """progression : 0 (très flou) à 1 (le plus net permis, encore un peu flou)."""
    progression = max(0.0, min(progression, 1.0))
    part = FLOU_DEBUT * (FLOU_FIN / FLOU_DEBUT) ** progression
    return image.filter(ImageFilter.GaussianBlur(max(image.size) * part))
