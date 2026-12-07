"""Deux rappels simultanes sur un meme media_player ne doivent pas faire
lire le volume d'annonce (deja releve) comme volume 'precedent' : le volume
d'origine doit etre restaure une seule fois, apres la derniere annonce."""

import asyncio
from unittest.mock import MagicMock

from custom_components.programme_tnt_fr import reminders as R

PLAYER = "media_player.salon"


def _setup(initial_volume):
    state = {"v": initial_volume}
    log = []

    class _States:
        def get(self, entity_id):
            obj = MagicMock()
            obj.attributes = {"volume_level": state["v"]}
            return obj

    async def _call(domain, service, data=None, target=None, **kwargs):
        if (domain, service) == ("media_player", "volume_set"):
            state["v"] = data["volume_level"]
            log.append(data["volume_level"])
        elif (domain, service) == ("tts", "speak"):
            await asyncio.sleep(0)

    hass = MagicMock()
    hass.states = _States()
    hass.services.async_call = _call
    hass.config_entries.async_entries.return_value = []
    hass.data = {}
    manager = R._ReminderManager(hass, MagicMock())
    manager._alexa_notify_slug = lambda entity_id: None
    return manager, state, log


def _reminder(title):
    return {
        "id": title,
        "channel_name": "TF1",
        "program_title": title,
        "minutes_before": 10,
        "targets": [],
        "media_player_targets": [PLAYER],
        "tts_engine": "tts.x",
        "announce_volume": 0.8,
    }


def _fast_sleep(monkeypatch):
    real_sleep = asyncio.sleep

    async def fast(delay):
        await real_sleep(0.01)

    monkeypatch.setattr(R.asyncio, "sleep", fast)


def test_simultaneous_reminders_restore_original_volume(monkeypatch):
    _fast_sleep(monkeypatch)
    manager, state, log = _setup(0.2)

    async def main():
        await asyncio.gather(
            manager._async_notify(_reminder("A")), manager._async_notify(_reminder("B"))
        )

    asyncio.run(main())
    assert state["v"] == 0.2


def test_single_reminder_still_restores_volume(monkeypatch):
    _fast_sleep(monkeypatch)
    manager, state, log = _setup(0.3)
    asyncio.run(manager._async_notify(_reminder("A")))
    assert log == [0.8, 0.3]
    assert state["v"] == 0.3


def test_sequential_reminders_each_restore(monkeypatch):
    _fast_sleep(monkeypatch)
    manager, state, log = _setup(0.4)

    async def main():
        await manager._async_notify(_reminder("A"))
        await manager._async_notify(_reminder("B"))

    asyncio.run(main())
    assert state["v"] == 0.4
    assert log == [0.8, 0.4, 0.8, 0.4]
