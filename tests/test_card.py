"""Garde-fous sur la carte Lovelace embarquee."""

import json
import re
from pathlib import Path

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
