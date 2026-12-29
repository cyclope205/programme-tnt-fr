"""Demarrage en deux temps : flux TNT d'abord, guide complet en arriere-plan."""

import asyncio
from unittest.mock import AsyncMock

from custom_components.programme_tnt_fr.const import XMLTV_TNT_URL, XMLTV_URL
from custom_components.programme_tnt_fr.coordinator import ProgrammeTntFrCoordinator

TNT_XML = b'<tv><channel id="TF1.fr"><display-name>TF1</display-name></channel></tv>'
FULL_XML = (
    b'<tv><channel id="TF1.fr"><display-name>TF1</display-name></channel>'
    b'<channel id="RTL9.fr"><display-name>RTL9</display-name></channel></tv>'
)


class _Resp:
    def __init__(self, body, ok=True):
        self.status = 200
        self.headers = {"ETag": "v1"}
        self._body = body
        self._ok = ok

    def raise_for_status(self):
        if not self._ok:
            raise RuntimeError("HTTP 500")

    async def read(self):
        return self._body


class _Session:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    async def get(self, url, timeout=None, headers=None):
        self.calls.append((url, dict(headers or {})))
        return self.responses.pop(0)


class _Hass:
    def __init__(self):
        self.tasks = []

    async def async_add_executor_job(self, fn, *args):
        return fn(*args)

    def async_create_background_task(self, coro, name):
        task = asyncio.get_running_loop().create_task(coro)
        self.tasks.append(task)
        return task


def _coordinator(responses, channels=("TF1.fr", "RTL9.fr"), pending=True):
    c = ProgrammeTntFrCoordinator.__new__(ProgrammeTntFrCoordinator)
    c.hass = _Hass()
    c._channels = list(channels)
    c._xmltv_url = XMLTV_URL
    c._full_pending = pending
    c._full_task = None
    c._tmdb_api_key = None
    c._session = _Session(responses)
    c._programmes_by_channel = {}
    c._channels_meta = {}
    c._last_fetch = None
    c._etag = None
    c._last_modified = None
    c._tmdb_poster_cache = {}
    c._tmdb_failure_counts = {}
    c._tmdb_retry_after = {}
    c._parse_xmltv_bytes = _parse_keeping_channels
    c.async_refresh = AsyncMock()
    return c


def _parse_keeping_channels(raw, wanted):
    meta, programmes = ProgrammeTntFrCoordinator._parse_xmltv_bytes(raw, wanted)
    return meta, programmes or {channel_id: [] for channel_id in meta}


def test_first_refresh_returns_before_the_full_feed_is_loaded():
    async def scenario():
        c = _coordinator([_Resp(TNT_XML), _Resp(FULL_XML)])
        data = await c._async_update_data()
        assert [u for u, _ in c._session.calls] == [XMLTV_TNT_URL]
        assert set(data) == {"TF1.fr", "RTL9.fr"}
        assert data["RTL9.fr"]["channel_name"] != "RTL9.fr"
        assert c._etag is None
        await c.hass.tasks[0]
        assert c._session.calls[1] == (XMLTV_URL, {})
        assert "RTL9.fr" in c._channels_meta
        assert c._etag == "v1" and c._full_pending is False
        c.async_refresh.assert_awaited_once()

    asyncio.run(scenario())


def test_failed_full_feed_keeps_tnt_and_retries():
    async def scenario():
        c = _coordinator([_Resp(TNT_XML), _Resp(b"", ok=False), _Resp(FULL_XML)])
        await c._async_update_data()
        await c.hass.tasks[0]
        assert c._full_pending is True and "TF1.fr" in c._channels_meta
        await c._async_update_data()
        await c.hass.tasks[1]
        assert c._full_pending is False and "RTL9.fr" in c._channels_meta
        assert [u for u, _ in c._session.calls] == [XMLTV_TNT_URL, XMLTV_URL, XMLTV_URL]

    asyncio.run(scenario())


def test_failed_tnt_feed_falls_back_to_full_feed():
    async def scenario():
        c = _coordinator([_Resp(b"", ok=False), _Resp(FULL_XML)])
        await c._async_update_data()
        assert [u for u, _ in c._session.calls] == [XMLTV_TNT_URL, XMLTV_URL]
        assert c.hass.tasks == [] and "RTL9.fr" in c._channels_meta

    asyncio.run(scenario())


def test_no_staging_when_not_needed():
    async def scenario():
        c = _coordinator([_Resp(FULL_XML)], pending=False)
        await c._async_update_data()
        assert [u for u, _ in c._session.calls] == [XMLTV_URL]
        assert c.hass.tasks == []

    asyncio.run(scenario())


def test_cancel_stops_background_load():
    async def scenario():
        c = _coordinator([_Resp(TNT_XML), _Resp(FULL_XML)])
        await c._async_update_data()
        c.async_cancel_full_load()
        await asyncio.gather(c.hass.tasks[0], return_exceptions=True)
        assert c.hass.tasks[0].cancelled()

    asyncio.run(scenario())
