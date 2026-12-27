"""Garde-fous sur la carte Lovelace embarquee."""

import json
import re
import subprocess
from pathlib import Path

import pytest

COMPONENT = Path(__file__).parent.parent / "custom_components" / "programme_tnt_fr"
CARD = (COMPONENT / "www" / "programme-tnt-fr-card.js").read_text(encoding="utf-8")


def test_card_version_matches_manifest():
    """L'URL de la carte doit changer a chaque version (cache navigateur)."""
    version = json.loads((COMPONENT / "manifest.json").read_text(encoding="utf-8"))["version"]
    const = (COMPONENT / "const.py").read_text(encoding="utf-8")
    assert re.search(r'CARD_VERSION = "([^"]+)"', const).group(1) == version
    assert re.search(r'const CARD_VERSION = "([^"]+)"', CARD).group(1) == version


def test_card_editor_does_not_use_removed_ha_formfield():
    """ha-formfield n'existe plus dans Home Assistant (issue #22)."""
    assert 'createElement("ha-formfield")' not in CARD


def test_card_exposes_tonight_view_and_its_toggle():
    """Vue "Ce soir" (issue #22) : bouton d'en-tete et interrupteur de l'editeur."""
    assert '["tonight", "Ce soir", "show_tonight"]' in CARD
    assert 'addToggle("show_tonight"' in CARD


def test_tonight_grid_follows_columns_option() -> None:
    """La vue Ce soir suit le reglage du nombre de jaquettes (columns)."""
    rule = next(line for line in CARD.splitlines() if '".tonight-grid {' in line)
    assert "repeat(var(--tntfr-columns, 2), minmax(0, 1fr))" in rule


def _image_url(url, config):
    """Execute la vraie fonction JS de la carte avec Node."""
    function = re.search(r"^  function programmeImageUrl\(.*?^  }\n", CARD, re.M | re.S)
    assert function, "programmeImageUrl absente de la carte"
    script = f"{function.group(0)}console.log(JSON.stringify(programmeImageUrl(...{json.dumps([url, config])})));"
    result = subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True)
    return json.loads(result.stdout)


SFR_HTTP = "http://static-cdn.tv.sfr.net/data/img/pl/1/2/3/4.jpg"
SFR_HTTPS = "https://static-cdn.tv.sfr.net/data/img/pl/1/2/3/4.jpg"


@pytest.mark.parametrize(
    ("url", "config", "expected"),
    [
        (SFR_HTTP, {}, SFR_HTTPS),
        (SFR_HTTP, None, SFR_HTTP),
        (SFR_HTTP, {"https_images": False}, SFR_HTTP),
        (SFR_HTTP, {"https_images": "true"}, SFR_HTTPS),
        (SFR_HTTP, {"https_images": True}, SFR_HTTPS),
        (SFR_HTTPS, {"https_images": True}, SFR_HTTPS),
        ("http://example.com/a.png", {"https_images": True}, "http://example.com/a.png"),
        (None, {"https_images": True}, None),
    ],
)
def test_https_images_option_is_on_by_default(url, config, expected):
    assert _image_url(url, config) == expected


def test_every_programme_icon_goes_through_https_option():
    assert "prog.poster || prog.icon" not in CARD
    assert "els.modalIcon.src = prog.icon;" not in CARD


def test_editor_has_https_images_switch():
    assert 'addToggle("https_images", ' in CARD


@pytest.mark.parametrize(
    ("category", "media_type", "rating", "votes", "expected"),
    [
        ("Film fantastique", "movie", 7.0, 16408, True),
        ("Film", "movie", 5.0, 1, True),
        ("Comédie", "movie", 7.9, 1540, True),
        ("Animation", "movie", 6.9, 6160, True),
        ("Histoire", "movie", 7.2, 1565, True),
        ("Histoire", "movie", 7.3, 3, False),
        ("Jeunesse", "movie", 6.0, 500, True),
        ("Jeu", "movie", 6.0, 500, False),
        ("Documentaire", "movie", 8.3, 900, False),
        ("Culture Infos", "movie", 8.0, 500, False),
        ("Spectacle", "movie", 6.0, 500, False),
        ("Série Dramatique", "movie", 7.0, 500, False),
        ("Comédie", "tv", 7.0, 500, False),
        ("Comédie", "movie", 0, 500, False),
    ],
)
def test_top_films_accepts_movies_filed_by_genre(category, media_type, rating, votes, expected):
    """Top films : un film classe par genre compte, un documentaire non."""
    function = re.search(r"^  function isTopFilm\(.*?^  }\n", CARD, re.M | re.S)
    assert function, "isTopFilm absente de la carte"
    args = json.dumps([category, media_type, rating, votes])
    script = f"{function.group(0)}console.log(JSON.stringify(isTopFilm(...{args})));"
    result = subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True)
    assert json.loads(result.stdout) is expected
