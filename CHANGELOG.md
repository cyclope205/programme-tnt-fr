# Changelog

Historique des versions de l'integration Programme TNT FR. Reconstitue a partir du
manifest.json et de l'historique Git ; le detail complet reste dans l'historique des
commits.

## 3.1.6 - 2027-01-01

### Corrigé

- 1re partie de soirée : un programme commencé avant 19h30 et débordant sur 21h15 (long film de fin d'après-midi) n'est plus retenu quand le suivant démarre au plus tard à 22h.

## 3.1.5 - 2026-12-29

### Modifié

- Démarrage plus rapide quand la sélection mêle chaînes TNT et chaînes hors TNT : le guide TNT (allégé) est chargé d'abord, puis le guide complet en arrière-plan. Les chaînes hors TNT se remplissent quelques secondes plus tard.

## 3.1.4 - 2026-12-28

### Ajouté

- « Top films » : logo de la chaîne sur chaque affiche, avec zap au clic pour les chaînes présentes dans `zap_channel_scripts`.

### Modifié

- « Top films » propose maintenant 4 films au lieu de 3 (deux rangées complètes). Les médailles restent sur les 3 premiers.

## 3.1.3 - 2026-12-27

### Corrigé

- « Top films » : les films dont le flux TV indique seulement le genre (« Comédie », « Drame », « Animation »...) sont de nouveau pris en compte.
  Les documentaires, spectacles, concerts, séries et magazines restent écartés, ainsi que les fiches de moins de 20 votes hors catégorie « Film »/« Cinéma ».
- README : même correction dans l'exemple de carte Markdown « Top 3 films du soir » (à recopier si vous l'utilisez).

## 3.1.2 - 2026-12-25

### Corrigé

- Affiches manquantes dans l'application Android (issue #26) : les images de programme SFR que le flux TV donne en http sont demandees en https.
  Activee par defaut, desactivable avec `https_images: false` ou depuis l'editeur.

## 3.1.1 - 2026-12-23

### Corrigé

- La vue « Ce soir » applique maintenant le réglage « Nombre de jaquettes visibles » (`columns`).

## 3.1.0 - 2026-12-23

- Nouvelle vue "Ce soir" : la 1ere partie de soiree de toutes les chaines en vignettes,
  chaines favorites en premier, avec le detail et le rappel au clic (idee de l'issue #22).
  Activee par defaut, masquable avec `show_tonight: false` ou depuis l'editeur.
- Les boutons d'en-tete de la carte passent a la ligne quand la place manque.

## 3.0.17 - 2026-12-21

- Configuration de la carte : les libelles des interrupteurs et les noms des chaines
  s'affichent de nouveau sur les versions recentes de Home Assistant, qui ont retire
  `ha-formfield` (issue #22).
- Numero de version de la carte realigne sur celui de l'integration (reste a 3.0.2),
  pour que le navigateur recharge la carte apres la mise a jour.

## 3.0.16 - 2026-12-07

- Ajoute les 4 libelles anglais manquants dans la configuration et les options.
- Marque le SHA-1 des identifiants de rappel comme non destine a la securite
  (identifiants inchanges).

## 3.0.15 - 2026-12-07

- Corrige le cache XMLTV : l'ETag et le Last-Modified ne sont memorises qu'apres une
  lecture et un parsing reussis (avant, un echec rendait la requete suivante
  conditionnelle et le cache n'etait plus rafraichi).
- Un rappel dont l'heure de debut n'a pas de fuseau horaire est refuse avec une erreur
  claire au lieu d'une exception.
- Restaure correctement le volume d'origine quand plusieurs rappels se chevauchent sur
  un meme lecteur.
- L'etape "general" des options conserve desormais les autres reglages (appareils de
  notification, lecteurs, moteur TTS, volume d'annonce).

## 3.0.14 - 2026-11-06

- Telechargement allege du flux XMLTV : quand la selection de chaines ne contient que
  des chaines TNT standards, l'integration telecharge desormais `xmltv_tnt.xml`
  (~10 Mo) au lieu du guide complet `xmltv_fr.xml` (~80 Mo), ce qui reduit le pic
  memoire et le temps de demarrage. Deduit automatiquement de la selection de chaines,
  sans nouvelle option de configuration (issue #14).

## 3.0.3 - 2026-10-11

- Ajout d'une etape de validation syntaxe JavaScript (node --check) dans la CI, pour detecter les erreurs dans la carte Lovelace avant qu'elles n'atteignent les utilisateurs.

## 3.0.0 - 2026-09-29
Version majeure de communication avec TMDB (breaking change).

- Delai progressif (backoff exponentiel) sur les echecs de recherche d'affiche TMDB :
  apres un echec, le prochain essai pour ce titre est reporte (5 min, 10, 20 min...),
  jusqu'a un plafond de 240 minutes, au lieu de retenter a chaque cycle de
  rafraichissement. Evite une charge de fond permanente sur l'API TMDB, notamment
  avec la cle TMDB partagee.
- README : recommande fortement l'usage d'une cle TMDB personnelle pour eviter le
  rate limit de la cle partagee.

## 2.5.14 - 2026-09-29
- Corrige les collisions de titres homonymes dans le cache TMDB : le cache est desormais
  indexe par (titre, categorie) plutot que par titre seul.

## 2.5.13 - 2026-09-28
- Corrige le decalage de version de la carte Lovelace (CARD_VERSION resynchronise
  avec le manifest).

## 2.5.11 - 2.5.12 - 2026-09-28
- Purge le cache TMDB des titres qui ne sont plus presents dans le flux XMLTV, et
  couverture de tests ajoutee pour cette purge.
- Evite un faux rapprochement TMDB vers un film pour les programmes de type societe /
  debat.

## 2.5.1 - 2.5.10 - 2026-09-20 / 2026-09-21
Serie rapide de correctifs mineurs et de resynchronisations de version entre le
manifest et la carte Lovelace (aucune release ne comporte de description detaillee
individuelle dans l'historique Git).

## 2.5.0 - 2026-09-20
- Ajoute la prise en charge des chaines belges (rangee A a suivre).

## Versions anterieures a 2.5.0
Non detaillees ici ; se referer a l'historique Git du depot.
