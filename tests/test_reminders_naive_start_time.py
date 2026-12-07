"""Un start_time sans fuseau horaire doit etre refuse proprement
(ServiceValidationError) au lieu de lever un TypeError lors de la comparaison
avec dt_util.now() (datetime aware)."""

import asyncio
from datetime import timedelta
from unittest.mock import AsyncMock, MagicMock

import pytest
from homeassistant.exceptions import ServiceValidationError
from homeassistant.util import dt as dt_util

from custom_components.programme_tnt_fr.reminders import _ReminderManager


class _Entry:
    def __init__(self):
        self.data = {}
        self.options = {"notify_target": ["notify.mobile_app_iphone_fred"]}


class _Store:
    async def async_load(self):
        return None

    async def async_save(self, data):
        pass


class _Call:
    def __init__(self, data):
        self.data = data


def _manager():
    hass = MagicMock()
    hass.config_entries.async_entries.return_value = [_Entry()]
    hass.data = {}
    hass.services.async_call = AsyncMock()
    hass.services.has_service = MagicMock(return_value=False)
    return _ReminderManager(hass, _Store())


def test_naive_start_time_raises_service_validation_error():
    naive = (dt_util.now() + timedelta(days=1)).replace(tzinfo=None).isoformat()
    call = _Call(
        {
            "channel_name": "TF1",
            "program_title": "JT",
            "start_time": naive,
            "minutes_before": 10,
        }
    )
    with pytest.raises(ServiceValidationError):
        asyncio.run(_manager().async_handle_schedule(call))
