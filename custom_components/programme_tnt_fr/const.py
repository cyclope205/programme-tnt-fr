"""Constants for the Programme TNT FR integration."""

import base64
from datetime import time

DOMAIN = "programme_tnt_fr"

# Served-card cache-busting version, also returned via the
# programme_tnt_fr/version websocket command so the card can detect a
# stale cached copy of itself against the actually-installed backend.
CARD_VERSION = "3.1.6"

# XML TV Fr - flux dedie aux chaines de la TNT francaise.
# Source et credits : https://github.com/racacax/XML-TV-Fr
XMLTV_URL = "https://xmltvfr.fr/xmltv/xmltv_fr.xml"

# Flux allege : uniquement les chaines de la TNT francaise standard
# (~10 Mo decompresse, contre ~80 Mo pour le flux complet ci-dessus).
# Verifie : il contient exactement les chaines de TNT_CHANNELS ci-dessous,
# ni les chaines belges (RTBF_CHANNELS) ni les chaines "extra"
# (EXTRA_CHANNELS). Utilise automatiquement par le coordinator (voir
# __init__.py) quand la selection de chaines de l'utilisateur ne contient
# aucune de ces dernieres.
XMLTV_TNT_URL = "https://xmltvfr.fr/xmltv/xmltv_tnt.xml"

CONF_CHANNELS = "channels"
CONF_CHANNELS_FRANCE = "channels_france"
CONF_CHANNELS_BELGIQUE = "channels_belgique"
CONF_NOTIFY_TARGET = "notify_target"
CONF_MEDIA_PLAYER_TARGETS = "media_player_targets"
CONF_TTS_ENGINE = "tts_engine"
CONF_ANNOUNCE_VOLUME = "announce_volume"
CONF_REMINDER_PROFILES = "reminder_profiles"

# Cle API TMDB (The Movie Database) optionnelle : si renseignee, l'integration
# tente de recuperer une affiche officielle (films et series) pour chaque
# programme via l'API publique TMDB, en complement de l'image fournie par le
# flux XMLTV (qui n'est pas toujours une vraie jaquette). Facultatif : sans
# cle, le comportement precedent (image du flux XMLTV) est inchange.
CONF_TMDB_API_KEY = "tmdb_api_key"
TMDB_SEARCH_MOVIE_URL = "https://api.themoviedb.org/3/search/movie"
TMDB_SEARCH_TV_URL = "https://api.themoviedb.org/3/search/tv"
TMDB_IMAGE_BASE_URL = "https://image.tmdb.org/t/p/w500"

# Cle TMDB partagee par defaut : cela evite a chaque utilisateur de devoir
# creer un compte TMDB pour profiter des jaquettes. Usage strictement non
# commercial (voir la section Credits du README pour attribution requise
# par TMDB). Les utilisateurs qui le souhaitent peuvent renseigner leur
# propre cle dans les options de integration : celle-ci a alors priorite.
_DEFAULT_TMDB_API_KEY_B64 = "MzE4MGVkZTFmMGVhNGM3NzNiOWQ1NGY0NTAyMDE0M2M="
DEFAULT_TMDB_API_KEY = base64.b64decode(_DEFAULT_TMDB_API_KEY_B64).decode("ascii")

# La liste complete est re-telechargee au plus une fois par heure.
# Le calcul "en ce moment / soiree" est, lui, rafraichi toutes les 5 minutes
# a partir des donnees deja en cache, sans nouvelle requete reseau.
UPDATE_INTERVAL_MINUTES = 5
FETCH_MIN_INTERVAL_MINUTES = 60

# Heuristique (heure locale) pour decouper la soiree en deux parties : on
# cherche le programme diffuse a cet instant precis, et seulement si aucun
# programme ne couvre cet instant (ex: coupure pub) on prend le premier qui
# demarre juste apres. Cela evite qu'un tres court programme de transition
# (bande-annonce, interstitiel de quelques minutes) ne soit choisi a la
# place du programme vedette de la soiree.
PRIME_TIME_START = time(21, 15)
# Un programme lance avant cette heure et qui deborde sur 21h15 ne compte pas
# comme 1re partie de soiree si le suivant demarre avant la limite ci-dessous.
PRIME_TIME_EARLIEST_START = time(19, 30)
PRIME_TIME_LATEST_START = time(22, 0)
LATE_NIGHT_START = time(22, 40)
DAY_RESET = time(5, 0)

# Chaines standard de la TNT francaise telles que publiees par xmltvfr.fr
# (https://xmltvfr.fr/channels.php?guide=tnt). Cle = identifiant XMLTV du
# flux, valeur = nom convivial affiche dans Home Assistant.
TNT_CHANNELS = {
    "TF1.fr": "TF1",
    "France2.fr": "France 2",
    "France3.fr": "France 3",
    "CanalPlus.fr": "Canal+",
    "France5.fr": "France 5",
    "M6.fr": "M6",
    "Arte.fr": "Arte",
    "W9.fr": "W9",
    "TMC.fr": "TMC",
    "NT1.fr": "TFX",
    "LaChaineParlementaire.fr": "LCP",
    "France4.fr": "France 4",
    "BFMTV.fr": "BFM TV",
    "CNews.fr": "CNews",
    "CStar.fr": "CStar",
    "Gulli.fr": "Gulli",
    "T18.fr": "T18",
    "NOVO19.fr": "NOVO19",
    "TF1SeriesFilms.fr": "TF1 Series Films",
    "LEquipe21.fr": "L'Equipe",
    "6ter.fr": "6ter",
    "Numero23.fr": "RMC Story",
    "RMCDecouverte.fr": "RMC Decouverte",
    "Cherie25.fr": "RMC Life",
    "LCI.fr": "LCI",
    "FranceInfo.fr": "franceinfo",
    "ParisPremiere.fr": "Paris Premiere",
    "CanalPlusSport.fr": "Canal+ Sport",
    "CanalPlusCinema.fr": "Canal+ Cinema",
    "PlanetePlus.fr": "Planete+",
}

# Par defaut, l'integration suit TOUTES les chaines de la liste ci-dessus.
DEFAULT_CHANNELS = list(TNT_CHANNELS.keys())

# Chaines belges de la RTBF, issues du guide complet xmltvfr.fr.
RTBF_CHANNELS = {
    "LaUne.be": "La Une",
    "LaDeux.be": "Tipik",
    "LaTrois.be": "La Trois",
}

# Chaines supplementaires (hors TNT) proposees en option, issues du guide
# complet xmltvfr.fr (https://xmltvfr.fr/channels.php?guide=france). Tri
# manuel : chaines francaises nationales grand public uniquement (pas de
# regional/local, pas de flux multiplex numerotes, pas de Belgique/Suisse,
# pas de contenu adulte).
EXTRA_CHANNELS = {
    "CanalPlusSeries.fr": "Canal+ Series",
    "CanalPlusDocs.fr": "Canal+ Docs",
    "CanalPlusKIDS.fr": "Canal+ Kids",
    "CanalPlusGrandEcran.fr": "Canal+ Grand Ecran",
    "CanalPlusBoxOffice.fr": "Canal+ Box Office",
    "CanalPlusFoot.fr": "Canal+ Foot",
    "CanalPlusSport360.fr": "Canal+ Sport 360",
    "CanalPlusLigue1.fr": "Canal+ Ligue 1",
    "CanalPlusPremierLeague.fr": "Canal+ Premier League",
    "CinePlusPremier.fr": "OCS",
    "CinePlusClassic.fr": "Cine+ Classic",
    "CinePlusClub.fr": "Cine+ Festival",
    "CinePlusEmotion.fr": "Cine+ Emotion",
    "CinePlusFamiz.fr": "Cine+ Family",
    "CinePlusFrisson.fr": "Cine+ Frisson",
    "Eurosport1.fr": "Eurosport 1",
    "Eurosport2.fr": "Eurosport 2",
    "beINSPORTS1.fr": "beIN Sports 1",
    "beINSPORTS2.fr": "beIN Sports 2",
    "beINSPORTS3.fr": "beIN Sports 3",
    "RMCSport1.fr": "RMC Sport 1",
    "RMCSport2.fr": "RMC Sport 2",
    "RMCSport3.fr": "RMC Sport 3",
    "DAZN.fr": "DAZN 1",
    "InfosportPlus.fr": "Infosport+",
    "GolfPlus.fr": "Golf+",
    "ChasseEtPeche.fr": "Chasse et Peche",
    "Equidia.fr": "Equidia",
    "ChevalTV.fr": "Cheval TV",
    "DiscoveryChannel.fr": "Discovery Channel",
    "DiscoveryInvestigation.fr": "Discovery Investigation",
    "DiscoveryScience.fr": "TLC",
    "NatGeoWild.fr": "NatGeoWild",
    "NationalGeographic.fr": "National Geographic",
    "Histoire.fr": "Histoire",
    "TouteHistoire.fr": "Toute l'Histoire",
    "UshuaiaTV.fr": "Ushuaia TV",
    "Animaux.fr": "Animaux",
    "Seasons.fr": "Seasons",
    "DisneyChannel.fr": "Disney Channel",
    "DisneyJunior.fr": "Disney Junior",
    "DisneyXD.fr": "Disney XD",
    "Nickelodeon.fr": "Nickelodeon",
    "NickelodeonJunior.fr": "Nickelodeon Junior",
    "Nickelodeon4Teen.fr": "Nickelodeon Teen",
    "CartoonNetwork.fr": "Cartoon Network",
    "Boomerang.fr": "Boomerang",
    "CanalJ.fr": "Canal J",
    "PIWI.fr": "Piwi+",
    "TIJI.fr": "TiJi",
    "Mangas.fr": "Mangas",
    "TeleToonPlus.fr": "TeleToon+",
    "MTV.fr": "MTV",
    "MCM.fr": "MCM",
    "M6Music.fr": "M6 Music",
    "NRJHits.fr": "NRJ Hits",
    "Mezzo.fr": "Mezzo",
    "ComediePlus.fr": "Comedie+",
    "ComedyCentral.fr": "Comedy Central",
    "CrimeDistrict.fr": "Crime District",
    "WarnerTV.fr": "WarnerTV",
    "Syfy.fr": "Syfy",
    "Euronews.fr": "Euronews",
    "France24.fr": "France 24",
    # Ajouts : 6 chaines thematiques les plus regardees (Mediamat Semestriel Mediametrie, janv-juin 2026)
    "RTL9.fr": "RTL9",
    "TvBreizh.fr": "TV Breizh",
    "PolarPlus.fr": "Polar+",
    "Teva.fr": "Teva",
    "serieclub.fr": "Serie Club",
    "AB1.fr": "AB1",
}

# Union des deux listes pour le formulaire de selection des chaines.
ALL_CHANNELS = {**TNT_CHANNELS, **EXTRA_CHANNELS, **RTBF_CHANNELS}

# Curated display order for the 30 standard TNT channels, matching the
# physical remote numbering with related channels grouped nearby (e.g.
# Canal+ variants right after Canal+, Planete+ right after France 5) -
# intentionally different from TNT_CHANNELS' own dict order above, which
# just mirrors this file's listing. This is the single source of truth:
# exposed to the card via the programme_tnt_fr/version websocket command
# (see __init__.py's _websocket_get_version), so the card no longer keeps
# its own hardcoded copy that could silently drift when a channel is
# added here and forgotten there. Channels not listed here (EXTRA_CHANNELS)
# have no defined rank and sort after all of these on the card.
CHANNEL_ORDER = {
    "TF1.fr": 1,
    "France2.fr": 2,
    "France3.fr": 3,
    "CanalPlus.fr": 3.1,
    "CanalPlusCinema.fr": 3.2,
    "CanalPlusSport.fr": 3.3,
    "France4.fr": 4,
    "France5.fr": 5,
    "PlanetePlus.fr": 5.1,
    "M6.fr": 6,
    "Arte.fr": 7,
    "LaChaineParlementaire.fr": 8,
    "W9.fr": 9,
    "TMC.fr": 10,
    "NT1.fr": 11,
    "Gulli.fr": 12,
    "BFMTV.fr": 13,
    "CNews.fr": 14,
    "LCI.fr": 15,
    "FranceInfo.fr": 16,
    "CStar.fr": 17,
    "T18.fr": 18,
    "NOVO19.fr": 19,
    "TF1SeriesFilms.fr": 20,
    "LEquipe21.fr": 21,
    "6ter.fr": 22,
    "Numero23.fr": 23,
    "RMCDecouverte.fr": 24,
    "Cherie25.fr": 25,
    "ParisPremiere.fr": 26,
    "LaUne.be": 27,
    "LaDeux.be": 28,
    "LaTrois.be": 29,
}
