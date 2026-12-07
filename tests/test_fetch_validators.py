"""ETag / Last-Modified ne doivent etre memorises qu'apres un telechargement
ET un parsing reussis : sinon, apres un echec de lecture/parsing, la requete
suivante est conditionnelle, le serveur repond 304 et le cache reste vide ou
perime sans aucune erreur."""

import asyncio
from unittest.mock import MagicMock

import pytest

from custom_components.programme_tnt_fr.coordinator import ProgrammeTntFrCoordinator

VALID_XML = b'<tv><channel id="TF1.fr"><display-name>TF1</display-name></channel></tv>'


class _Resp:
    def __init__(self, status, headers=None, body=b""):
        self.status = status
        self.headers = headers or {}
        self._body = body

    def raise_for_status(self):
        pass

    async def read(self):
        return self._body


class _Session:
    def __init__(self, responses):
        self._responses = list(responses)
        self.sent_headers = []

    async def get(self, url, timeout=None, headers=None):
        self.sent_headers.append(dict(headers or {}))
        return self._responses.pop(0)


def _coordinator(responses):
    hass = MagicMock()

    async def _exe(fn, *args):
        return fn(*args)

    hass.async_add_executor_job = _exe
    c = ProgrammeTntFrCoordinator.__new__(ProgrammeTntFrCoordinator)
    c.hass = hass
    c._channels = ["TF1.fr"]
    c._xmltv_url = "http://x"
    c._etag = None
    c._last_modified = None
    c._session = _Session(responses)
    c._programmes_by_channel = {}
    c._channels_meta = {}
    return c


def test_validators_not_stored_when_parse_fails():
    c = _coordinator([_Resp(200, {"ETag": "v1", "Last-Modified": "lm1"}, b"<tv><broken")])
    with pytest.raises(Exception):
        asyncio.run(c._fetch_and_parse())
    assert c._etag is None
    assert c._last_modified is None


def test_next_request_is_unconditional_after_failed_parse():
    c = _coordinator(
        [
            _Resp(200, {"ETag": "v1"}, b"<tv><broken"),
            _Resp(200, {"ETag": "v1"}, VALID_XML),
        ]
    )
    with pytest.raises(Exception):
        asyncio.run(c._fetch_and_parse())
    asyncio.run(c._fetch_and_parse())
    assert c._session.sent_headers[1] == {}
    assert "TF1.fr" in c._channels_meta


def test_validators_stored_after_success_and_reused():
    c = _coordinator(
        [
            _Resp(200, {"ETag": "v1", "Last-Modified": "lm1"}, VALID_XML),
            _Resp(304),
        ]
    )
    asyncio.run(c._fetch_and_parse())
    assert c._etag == "v1" and c._last_modified == "lm1"
    asyncio.run(c._fetch_and_parse())
    assert c._session.sent_headers[1] == {"If-None-Match": "v1"}
    assert "TF1.fr" in c._channels_meta
