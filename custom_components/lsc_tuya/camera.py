from __future__ import annotations

import asyncio
from datetime import timedelta
import logging
from xml.sax.saxutils import escape

from homeassistant.components.camera import Camera, CameraEntityFeature
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import CONF_HOST, CONF_PASSWORD, CONF_PORT, CONF_USERNAME, DOMAIN

_LOGGER = logging.getLogger(__name__)


def _soap(body: str) -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<s:Envelope xmlns:s="http://www.w3.org/2003/05/soap-envelope">'
        f"<s:Body>{body}</s:Body></s:Envelope>"
    )


async def _call(session, url, body, auth):
    async with session.post(
        url,
        data=_soap(body),
        headers={"Content-Type": "application/soap+xml; charset=utf-8"},
        auth=auth,
        timeout=8,
    ) as response:
        response.raise_for_status()
        return await response.text()


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    data = entry.data
    entity = LscTuyaCamera(hass, entry)
    async_add_entities([entity])

    async def move(call: ServiceCall) -> None:
        await entity.ptz_move(call.data["pan"], call.data["tilt"], call.data["speed"])
        await asyncio.sleep(call.data["duration"])
        await entity.ptz_stop()

    async def stop(call: ServiceCall) -> None:
        await entity.ptz_stop()

    async def home(call: ServiceCall) -> None:
        await entity.ptz_home()

    if not hass.services.has_service(DOMAIN, "ptz_move"):
        hass.services.async_register(
            DOMAIN,
            "ptz_move",
            move,
            schema=None,
        )
        hass.services.async_register(DOMAIN, "ptz_stop", stop)
        hass.services.async_register(DOMAIN, "ptz_home", home)


class LscTuyaCamera(Camera):
    _attr_name = "LSC Camera"
    _attr_supported_features = CameraEntityFeature.STREAM
    _attr_should_poll = False

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__()
        self.hass = hass
        self.entry = entry
        self._attr_unique_id = entry.entry_id
        self._host = entry.data[CONF_HOST]
        self._onvif = f"http://{self._host}:{entry.data[CONF_PORT]}"
        self._rtsp = f"rtsp://{self._host}:{entry.data['rtsp_port']}/main_ch"
        username = entry.data.get(CONF_USERNAME, "")
        password = entry.data.get(CONF_PASSWORD, "")
        self._auth = (username, password) if username else None
        self._session = async_get_clientsession(hass)
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": f"LSC Camera {self._host}",
            "manufacturer": "interthings",
            "model": "IPCamera",
        }

    @property
    def stream_source(self) -> str:
        return self._rtsp

    async def async_camera_image(self, width=None, height=None):
        # The camera advertises this ONVIF snapshot URI without the ONVIF
        # control port (8080). Keep it separate from the SOAP service base.
        url = f"http://{self._host}/cgi-bin/snapshot.sh"
        try:
            async with self._session.get(url, auth=self._auth, timeout=8) as response:
                response.raise_for_status()
                return await response.read()
        except Exception as err:
            # Some firmware advertises a snapshot URI that is not enabled.
            # Keep the RTSP camera entity available in that case.
            _LOGGER.debug("Snapshot unavailable at %s: %s", url, err)
            return None

    async def ptz_move(self, pan: float, tilt: float, speed: float) -> None:
        body = (
            '<tptz:ContinuousMove xmlns:tptz="http://www.onvif.org/ver20/ptz/wsdl">'
            '<tptz:ProfileToken>Profile_0</tptz:ProfileToken>'
            f'<tptz:Velocity><tt:PanTilt xmlns:tt="http://www.onvif.org/ver10/schema" '
            f'x="{pan * speed:.3f}" y="{tilt * speed:.3f}"/></tptz:Velocity>'
            '</tptz:ContinuousMove>'
        )
        await _call(self._session, f"{self._onvif}/onvif/ptz_service", body, self._auth)

    async def ptz_stop(self) -> None:
        body = (
            '<tptz:Stop xmlns:tptz="http://www.onvif.org/ver20/ptz/wsdl">'
            '<tptz:ProfileToken>Profile_0</tptz:ProfileToken>'
            '<tptz:PanTilt>true</tptz:PanTilt></tptz:Stop>'
        )
        await _call(self._session, f"{self._onvif}/onvif/ptz_service", body, self._auth)

    async def ptz_home(self) -> None:
        body = (
            '<tptz:GotoHomePosition xmlns:tptz="http://www.onvif.org/ver20/ptz/wsdl">'
            '<tptz:ProfileToken>Profile_0</tptz:ProfileToken></tptz:GotoHomePosition>'
        )
        await _call(self._session, f"{self._onvif}/onvif/ptz_service", body, self._auth)
