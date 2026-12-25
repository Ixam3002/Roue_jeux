"""Télécharge des images (célébrités, monuments, personnages, fruits/légumes, animaux)
pour le mini-jeu « Image floue » depuis Wikipédia.

Usage : .venv/bin/python outils/telecharger_images.py [--max N]

Les images vont dans image/internet/ ; le nom du fichier est la réponse affichée.
Une image déjà téléchargée (ou déjà présente dans image/) n'est pas retéléchargée.
Aucune donnée personnelle n'est envoyée : ce sont de simples requêtes de lecture.
"""

import argparse
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
DOSSIER = RACINE / "image"
SORTIE = DOSSIER / "internet"
API = "https://fr.wikipedia.org/w/api.php"
CLIENT = "RoueDeNoelJeu/1.0 (jeu de societe personnel, lecture seule)"
LARGEUR = 900

# nom affiché (= réponse) : titre de la page Wikipédia
SUJETS = {
    "Célébrités": {
        "Zinédine Zidane": "Zinédine Zidane", "Lionel Messi": "Lionel Messi", "Usain Bolt": "Usain Bolt",
        "Serena Williams": "Serena Williams", "Muhammad Ali": "Mohamed Ali (boxeur)",
        "Michael Jordan": "Michael Jordan", "Marilyn Monroe": "Marilyn Monroe",
        "Audrey Hepburn": "Audrey Hepburn", "Charlie Chaplin": "Charlie Chaplin",
        "Elvis Presley": "Elvis Presley", "John Lennon": "John Lennon", "Bob Marley": "Bob Marley",
        "Madonna": "Madonna", "Beyoncé": "Beyoncé", "Rihanna": "Rihanna", "Lady Gaga": "Lady Gaga",
        "Brad Pitt": "Brad Pitt", "Tom Cruise": "Tom Cruise", "Will Smith": "Will Smith",
        "Jean Dujardin": "Jean Dujardin", "Marion Cotillard": "Marion Cotillard",
        "Gérard Depardieu": "Gérard Depardieu", "Bourvil": "Bourvil", "Jean Reno": "Jean Reno",
        "Alain Delon": "Alain Delon", "Brigitte Bardot": "Brigitte Bardot", "Édith Piaf": "Édith Piaf",
        "Charles Aznavour": "Charles Aznavour", "Jacques Brel": "Jacques Brel",
        "Mozart": "Wolfgang Amadeus Mozart", "Beethoven": "Ludwig van Beethoven",
        "Pablo Picasso": "Pablo Picasso", "Salvador Dalí": "Salvador Dalí", "Frida Kahlo": "Frida Kahlo",
        "Marie Curie": "Marie Curie", "Isaac Newton": "Isaac Newton", "Nelson Mandela": "Nelson Mandela",
        "Gandhi": "Mohandas Karamchand Gandhi", "Martin Luther King": "Martin Luther King",
        "Winston Churchill": "Winston Churchill", "Charles de Gaulle": "Charles de Gaulle",
        "Abraham Lincoln": "Abraham Lincoln", "Steve Jobs": "Steve Jobs", "Bill Gates": "Bill Gates",
        "Stephen Hawking": "Stephen Hawking", "Pelé": "Pelé", "Diego Maradona": "Diego Maradona",
        "Roger Federer": "Roger Federer", "Novak Djokovic": "Novak Djokovic", "Tony Parker": "Tony Parker",
        "Zlatan Ibrahimović": "Zlatan Ibrahimović", "Neymar": "Neymar", "Adele": "Adele",
        "Shakira": "Shakira", "Mylène Farmer": "Mylène Farmer", "Dany Boon": "Dany Boon",
        "Jean-Paul Belmondo": "Jean-Paul Belmondo", "Sophie Marceau": "Sophie Marceau",
        "Yannick Noah": "Yannick Noah", "Stromae": "Stromae", "Gad Elmaleh": "Gad Elmaleh",
    },
    "Monuments": {
        "Notre-Dame de Paris": "Cathédrale Notre-Dame de Paris", "Sacré-Cœur": "Basilique du Sacré-Cœur de Montmartre",
        "Château de Versailles": "Château de Versailles", "Pyramide du Louvre": "Pyramide du Louvre",
        "Pont du Gard": "Pont du Gard", "Palais des Papes": "Palais des papes",
        "Taj Mahal": "Taj Mahal", "Grande Muraille de Chine": "Grande Muraille de Chine",
        "Pyramides de Gizeh": "Pyramides de Gizeh", "Sphinx de Gizeh": "Sphinx de Gizeh",
        "Machu Picchu": "Machu Picchu", "Tower Bridge": "Tower Bridge", "Sagrada Família": "Sagrada Família",
        "Parthénon": "Parthénon", "Petra": "Pétra", "Chichén Itzá": "Chichén Itzá",
        "Burj Khalifa": "Burj Khalifa", "Empire State Building": "Empire State Building",
        "Mont Rushmore": "Mont Rushmore", "Stonehenge": "Stonehenge", "Angkor Vat": "Angkor Vat",
        "Alhambra": "Alhambra", "Porte de Brandebourg": "Porte de Brandebourg", "Atomium": "Atomium",
        "Château de Chambord": "Château de Chambord", "Fontaine de Trevi": "Fontaine de Trevi",
        "Cathédrale Saint-Basile": "Cathédrale Saint-Basile-le-Bienheureux", "Kremlin": "Kremlin de Moscou",
        "Pont du Rialto": "Pont du Rialto", "Neuschwanstein": "Château de Neuschwanstein",
    },
    "Personnages de fiction": {
        "Donald Duck": "Donald Duck", "Dingo": "Dingo (personnage)", "Winnie l'ourson": "Winnie l'ourson",
        "Bugs Bunny": "Bugs Bunny", "Pikachu": "Pikachu", "Mario": "Mario (personnage)",
        "Sonic": "Sonic the Hedgehog", "Superman": "Superman", "Batman": "Batman",
        "Hulk": "Hulk", "Captain America": "Captain America", "Wonder Woman": "Wonder Woman",
        "Pinocchio": "Pinocchio", "Blanche-Neige": "Blanche-Neige", "Peter Pan": "Peter Pan",
        "Snoopy": "Snoopy", "Garfield": "Garfield", "Lucky Luke": "Lucky Luke (personnage)",
        "Lara Croft": "Lara Croft", "Luke Skywalker": "Luke Skywalker", "Chewbacca": "Chewbacca",
        "R2-D2": "R2-D2", "Gandalf": "Gandalf", "Sherlock Holmes": "Sherlock Holmes",
        "Zorro": "Zorro", "Robin des Bois": "Robin des Bois", "Dracula": "Dracula", "Kermit la grenouille": "Kermit la grenouille",
        "Hercule Poirot": "Hercule Poirot", "Cendrillon": "Cendrillon", "Pocahontas": "Pocahontas (personnage)",
        "Link": "Link (personnage)", "Donkey Kong": "Donkey Kong (personnage)", "Popeye": "Popeye",
        "Betty Boop": "Betty Boop", "Woody": "Woody (Toy Story)", "Buzz l'Éclair": "Buzz l'Éclair",
    },
    "Fruits et légumes": {
        "Fraise": "Fraise", "Cerise": "Cerise", "Citron": "Citron", "Orange": "Orange (fruit)",
        "Ananas": "Ananas", "Pastèque": "Pastèque", "Raisin": "Raisin", "Kiwi": "Kiwi (fruit)",
        "Mangue": "Mangue", "Poire": "Poire", "Pêche": "Pêche (fruit)", "Abricot": "Abricot",
        "Framboise": "Framboise", "Myrtille": "Myrtille", "Noix de coco": "Noix de coco",
        "Avocat": "Avocat (fruit)", "Tomate": "Tomate", "Carotte": "Carotte", "Pomme de terre": "Pomme de terre",
        "Aubergine": "Aubergine", "Courgette": "Courgette", "Brocoli": "Brocoli", "Poivron": "Poivron",
        "Maïs": "Maïs", "Champignon": "Champignon de Paris", "Citrouille": "Citrouille", "Oignon": "Oignon",
        "Ail": "Ail", "Radis": "Radis", "Concombre": "Concombre", "Chou-fleur": "Chou-fleur",
        "Artichaut": "Artichaut", "Piment": "Piment", "Betterave": "Betterave", "Grenade": "Grenade (fruit)",
        "Prune": "Prune", "Figue": "Figue", "Melon": "Melon", "Banane": "Banane (fruit)",
    },
    "Animaux": {
        "Lion": "Lion", "Koala": "Koala", "Kangourou": "Kangourou", "Chimpanzé": "Chimpanzé",
        "Dauphin": "Dauphin", "Requin blanc": "Grand requin blanc", "Baleine à bosse": "Baleine à bosse",
        "Manchot empereur": "Manchot empereur", "Flamant rose": "Flamant rose", "Paon": "Paon",
        "Aigle royal": "Aigle royal", "Papillon monarque": "Monarque (papillon)", "Crocodile": "Crocodile du Nil",
        "Caméléon": "Caméléon commun", "Escargot": "Escargot", "Pieuvre": "Poulpe commun",
        "Hippopotame": "Hippopotame", "Rhinocéros": "Rhinocéros blanc", "Dromadaire": "Dromadaire",
        "Lama": "Lama (animal)", "Renard roux": "Renard roux", "Lapin": "Lapin européen", "Cochon": "Porc",
        "Chèvre": "Chèvre domestique", "Coq": "Coq (animal)", "Chat": "Chat domestique", "Chien": "Chien",
        "Raton laveur": "Raton laveur", "Panthère noire": "Panthère noire", "Guépard": "Guépard",
        "Phoque": "Phoque commun", "Morse": "Morse", "Cygne": "Cygne tuberculé", "Toucan": "Toucan",
        "Colibri": "Colibri", "Paresseux": "Paresseux", "Zèbre des plaines": "Zèbre de Burchell",
        "Suricate": "Suricate", "Loutre": "Loutre d'Europe", "Perroquet": "Ara (oiseau)",
    },
}


def requete(url: str, essais: int = 5) -> bytes:
    """Lecture d'une URL ; en cas de « trop de requêtes » (429), on patiente puis on réessaie."""
    for essai in range(essais):
        demande = urllib.request.Request(url, headers={"User-Agent": CLIENT})
        try:
            with urllib.request.urlopen(demande, timeout=30) as reponse:
                return reponse.read()
        except urllib.error.HTTPError as erreur:
            if erreur.code != 429 or essai == essais - 1:
                raise
            attente = int(erreur.headers.get("Retry-After", "") or 0) or 10 * (essai + 1)
            print(f"  … trop de requêtes, pause de {attente} s")
            time.sleep(min(attente, 60))
    raise RuntimeError("inatteignable")


def adresse_image(titre: str) -> str | None:
    params = urllib.parse.urlencode({
        "action": "query", "titles": titre, "prop": "pageimages", "piprop": "thumbnail",
        "pithumbsize": LARGEUR, "redirects": 1, "format": "json"})
    pages = json.loads(requete(f"{API}?{params}"))["query"]["pages"]
    page = next(iter(pages.values()))
    return page.get("thumbnail", {}).get("source")


def reduire(brut: bytes, destination: Path) -> None:
    """Enregistre en JPEG de 700 px maximum (dépôt léger)."""
    import io

    from PIL import Image, ImageOps
    image = ImageOps.exif_transpose(Image.open(io.BytesIO(brut)))
    if image.mode in ("RGBA", "LA", "P"):
        fond = Image.new("RGB", image.size, "white")
        image = image.convert("RGBA")
        fond.paste(image, mask=image.split()[3])
        image = fond
    image = image.convert("RGB")
    image.thumbnail((700, 700))
    image.save(destination, quality=82)


def existe_deja(nom: str) -> bool:
    noms = {f.stem.casefold() for f in DOSSIER.rglob("*") if f.is_file()}
    return nom.casefold() in noms


def main() -> int:
    analyseur = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    analyseur.add_argument("--max", type=int, default=0, help="nombre maximal d'images à télécharger")
    arguments = analyseur.parse_args()
    SORTIE.mkdir(parents=True, exist_ok=True)

    telechargees, echecs = 0, []
    for categorie, sujets in SUJETS.items():
        for nom, titre in sujets.items():
            if existe_deja(nom):
                continue
            if arguments.max and telechargees >= arguments.max:
                break
            try:
                adresse = adresse_image(titre)
                if not adresse:
                    echecs.append(f"{nom} : pas d'image sur la page")
                    continue
                brut = requete(adresse)
                reduire(brut, SORTIE / f"{nom}.jpg")
                telechargees += 1
                print(f"[{categorie}] {nom}")
            except Exception as erreur:         # réseau, page absente… on continue
                echecs.append(f"{nom} : {erreur}")
            time.sleep(1.5)                     # politesse envers le serveur
    print(f"\n{telechargees} image(s) téléchargée(s) dans {SORTIE}")
    for ligne in echecs:
        print("  ✗", ligne)
    return 0


if __name__ == "__main__":
    sys.exit(main())
