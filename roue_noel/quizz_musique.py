"""Connexion Spotify pour le mini-jeu Quiz musique.

Dépendance : pip install spotipy

Variables d'environnement à définir :
SPOTIFY_CLIENT_ID, SPOTIFY_CLIENT_SECRET, SPOTIFY_REDIRECT_URI,
SPOTIFY_PLAYLIST_ID.

Le compte Spotify doit généralement disposer de Premium et avoir un appareil
Spotify actif (application de bureau, mobile ou enceinte compatible).
"""

import json
import os
import random
import subprocess
import sys
import time
import webbrowser
from pathlib import Path

from roue_noel.chemins import DONNEES, RACINE

SPOTIFY_CLIENT_ID = "738bd51c408645fd862fb29e9d14ea56"
SPOTIFY_CLIENT_SECRET = "66f8f92fb72d4144a40b76fc74bcde3e"
SPOTIFY_REDIRECT_URI = "http://127.0.0.1:8888/callback/"
SPOTIFY_PLAYLIST_ID = "https://open.spotify.com/playlist/2deB7QXrU3gWVcafQLv8qd"

DOSSIER = RACINE


def _ouvrir_spotify():
    """Ouvre l'application Spotify de l'ordinateur."""
    try:
        if sys.platform == "win32":
            os.startfile("spotify:")
        elif sys.platform == "darwin":
            subprocess.Popen(["open", "-a", "Spotify"])
        else:
            webbrowser.open("spotify:")
    except OSError:
        pass                    # pas d'application : le message d'erreur le dira


class QuizzMusique:
    def __init__(self, fichier_historique=DONNEES / "musiques_deja_entendues.json"):
        self.fichier_historique = Path(fichier_historique)
        self.deja_entendues = self._charger_historique()
        self.sp = None
        self.piste_actuelle = None

    def _charger_historique(self):
        try:
            with self.fichier_historique.open("r", encoding="utf-8") as fichier:
                data = json.load(fichier)
                return set(data if isinstance(data, list) else [])
        except (FileNotFoundError, json.JSONDecodeError):
            return set()

    def _sauvegarder_historique(self):
        with self.fichier_historique.open("w", encoding="utf-8") as fichier:
            json.dump(sorted(self.deja_entendues), fichier, ensure_ascii=False, indent=2)

    def connecter(self):
        """Initialise Spotipy via OAuth et retourne le client Spotify."""
        try:
            import spotipy
            from spotipy.oauth2 import SpotifyOAuth
        except ImportError as exc:
            raise RuntimeError(
                "Le module spotipy n'est pas installé. Lancez : pip install spotipy"
            ) from exc

        client_id = SPOTIFY_CLIENT_ID
        client_secret = SPOTIFY_CLIENT_SECRET
        redirect_uri = SPOTIFY_REDIRECT_URI
        if not client_id or not client_secret:
            raise RuntimeError(
                "Configurez SPOTIFY_CLIENT_ID et SPOTIFY_CLIENT_SECRET dans vos variables "
                "d'environnement. Voir CONFIGURATION_SPOTIFY.txt."
            )

        auth = SpotifyOAuth(
            client_id=client_id,
            client_secret=client_secret,
            redirect_uri=redirect_uri,
            scope="user-modify-playback-state user-read-playback-state",
            cache_path=str(DOSSIER / ".spotify_token_cache"),
            open_browser=True,
        )
        self.sp = spotipy.Spotify(auth_manager=auth)
        return self.sp

    def choisir_piste_aleatoire(self):
        """Choisit une piste ; redemande l'autorisation si elle a expiré."""
        try:
            return self._tirer_piste()
        except Exception as erreur:
            if "invalid_grant" not in str(erreur):
                raise
            (DOSSIER / ".spotify_token_cache").unlink(missing_ok=True)
            self.sp = None
            return self._tirer_piste()

    def _tirer_piste(self):
        """Choisit une piste non jouée de la playlist configurée."""
        if self.sp is None:
            self.connecter()

        playlist_id = SPOTIFY_PLAYLIST_ID
        if not playlist_id:
            raise RuntimeError("La variable SPOTIFY_PLAYLIST_ID n'est pas configurée.")

        pistes = []
        resultat = self.sp.playlist_items(
            playlist_id, additional_types=("track",), limit=100
        )
        while resultat:
            for element in resultat.get("items", []):
                element = element or {}
                piste = element.get("item") or element.get("track")
                if not piste or piste.get("is_local") or piste.get("type") != "track":
                    continue
                uri = piste.get("uri")
                if uri and uri not in self.deja_entendues:
                    pistes.append(piste)
            if resultat.get("next"):
                resultat = self.sp.next(resultat)
            else:
                break

        if not pistes:
            if not self.deja_entendues:
                raise RuntimeError("Aucun morceau lisible dans la playlist.")
            # Toutes les pistes ont été entendues : on repart sur un nouvel historique.
            self.deja_entendues.clear()
            self._sauvegarder_historique()
            return self._tirer_piste()

        self.piste_actuelle = random.choice(pistes)
        return self.piste_actuelle

    def lancer_piste(self):
        """Lance le morceau sélectionné sur l'appareil Spotify actif."""
        if self.sp is None:
            self.connecter()
        if self.piste_actuelle is None:
            self.choisir_piste_aleatoire()

        self.sp.start_playback(device_id=self._trouver_appareil(),
                               uris=[self.piste_actuelle["uri"]])
        self.deja_entendues.add(self.piste_actuelle["uri"])
        self._sauvegarder_historique()

    def _trouver_appareil(self, essais=10):
        """Identifiant d'un appareil Spotify, en ouvrant l'application au besoin."""
        for essai in range(essais):
            appareils = [a for a in self.sp.devices().get("devices", [])
                         if a.get("id") and not a.get("is_restricted")]
            if appareils:
                appareils.sort(key=lambda a: (not a.get("is_active"),
                                              a.get("type") != "Computer"))
                return appareils[0]["id"]
            if essai == 0:
                _ouvrir_spotify()
            time.sleep(1)
        raise RuntimeError("Aucun appareil trouvé. Ouvrez Spotify (compte Premium), "
                           "puis cliquez sur « Réessayer ».")

    def arreter(self):
        if self.sp is not None:
            try:
                self.sp.pause_playback()
            except Exception:
                # Le morceau peut avoir été arrêté ou l'appareil déconnecté entre-temps.
                pass

    def obtenir_reponse(self):
        if not self.piste_actuelle:
            return "Aucun morceau sélectionné."
        artistes = ", ".join(a["name"] for a in self.piste_actuelle.get("artists", []))
        return f'{self.piste_actuelle.get("name", "Titre inconnu")} — {artistes}'


if __name__ == "__main__":
    print("=== TEST DU QUIZZ MUSIQUE ===")

    try:
        # Vérification de la configuration Spotify
        import os

        client_id = SPOTIFY_CLIENT_ID
        client_secret = SPOTIFY_CLIENT_SECRET
        redirect_uri = SPOTIFY_REDIRECT_URI
        playlist_id = SPOTIFY_PLAYLIST_ID

        print("Configuration Spotify : OK")

        # Création de l'objet Spotify
        quizz = QuizzMusique()

        print("Connexion à Spotify : OK")

        # Récupération d'une musique
        musique = quizz.choisir_piste_aleatoire()
        quizz.lancer_piste()

        if musique:
            print("\nMusique récupérée avec succès !")
            print(f"Titre : {musique['name']}")
            print(f"Artiste(s) : {', '.join(a['name'] for a in musique['artists'])}")
            print(f"ID Spotify : {musique['id']}")
        else:
            print("Aucune musique n'a été récupérée.")

    except Exception as e:
        print("\nERREUR LORS DU TEST :")
        print(e)