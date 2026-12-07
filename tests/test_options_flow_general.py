"""L'etape 'general' des options ne doit pas effacer les autres options deja
enregistrees (notify_target, media_player_targets, tts_engine,
announce_volume...), que reminders.py relit comme valeurs par defaut ;
_save_profiles les conserve deja."""

import asyncio
from unittest.mock import MagicMock

from custom_components.programme_tnt_fr.config_flow import ProgrammeTntFrOptionsFlow


def _entry():
    entry = MagicMock()
    entry.data = {}
    entry.options = {
        "channels": ["TF1.fr"],
        "notify_target": ["notify.mobile_app_x"],
        "media_player_targets": ["media_player.salon"],
        "tts_engine": "tts.x",
        "announce_volume": 0.5,
        "tmdb_api_key": "old",
    }
    return entry


def _flow():
    flow = ProgrammeTntFrOptionsFlow(_entry())
    flow.hass = MagicMock()
    return flow


def test_general_step_preserves_other_options():
    result = asyncio.run(
        _flow().async_step_general(
            {"channels_france": ["TF1.fr", "France2.fr"], "channels_belgique": []}
        )
    )
    data = result["data"]
    assert data["notify_target"] == ["notify.mobile_app_x"]
    assert data["media_player_targets"] == ["media_player.salon"]
    assert data["tts_engine"] == "tts.x"
    assert data["announce_volume"] == 0.5


def test_general_step_still_applies_submitted_values():
    result = asyncio.run(
        _flow().async_step_general(
            {
                "channels_france": ["TF1.fr", "France2.fr"],
                "channels_belgique": [],
                "tmdb_api_key": "new",
            }
        )
    )
    data = result["data"]
    assert data["channels"] == ["TF1.fr", "France2.fr"]
    assert data["tmdb_api_key"] == "new"
    assert "reminder_profiles" in data
