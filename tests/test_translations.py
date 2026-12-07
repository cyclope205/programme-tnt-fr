"""Les traductions en/fr doivent exposer exactement les memes cles."""

import json
from pathlib import Path

_DIR = (
    Path(__file__).resolve().parent.parent
    / "custom_components"
    / "programme_tnt_fr"
    / "translations"
)


def _keys(node, prefix=""):
    if isinstance(node, dict):
        out = set()
        for key, value in node.items():
            out |= _keys(value, f"{prefix}/{key}")
        return out
    return {prefix}


def test_en_and_fr_translations_have_same_keys():
    en = _keys(json.loads((_DIR / "en.json").read_text(encoding="utf-8")))
    fr = _keys(json.loads((_DIR / "fr.json").read_text(encoding="utf-8")))
    assert en - fr == set(), f"cles seulement en en.json: {sorted(en - fr)}"
    assert fr - en == set(), f"cles seulement en fr.json: {sorted(fr - en)}"
