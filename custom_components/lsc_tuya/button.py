from __future__ import annotations

import asyncio

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .camera import _call
from .const import CONF_HOST, CONF_PASSWORD, CONF_PORT, CONF_USERNAME, DOMAIN


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities(
        [
            LscPtzButton(hass, entry, "Gauche", -1, 0),
            LscPtzButton(hass, entry, "Droite", 1, 0),
            LscPtzButton(hass, entry, "Haut", 0, 1),
            LscPtzButton(hass, entry, "Bas", 0, -1),
            LscPtzButton(hass, entry, "Stop", 0, 0, stop=True),
            LscPtzButton(hass, entry, "Position d’origine", 0, 0, home=True),
        ]
    )


class LscPtzButton(ButtonEntity):
    _attr_has_entity_name = True

    def __init__(self, hass, entry, label, pan, tilt, stop=False, home=False):
        self.hass = hass
        self.entry = entry
        self._attr_name = f"PTZ {label}"
        self._attr_unique_id = f"{entry.entry_id}_ptz_{label.lower().replace(' ', '_')}"
        self._pan = pan
        self._tilt = tilt
        self._stop = stop
        self._home = home
        self._session = async_get_clientsession(hass)
        host = entry.data[CONF_HOST]
        self._url = f"http://{host}:{entry.data[CONF_PORT]}/onvif/ptz_service"
        username = entry.data.get(CONF_USERNAME, "")
        password = entry.data.get(CONF_PASSWORD, "")
        self._auth = (username, password) if username else None
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": f"LSC Camera {host}",
            "manufacturer": "interthings",
            "model": "IPCamera",
        }

    async def async_press(self) -> None:
        if self._home:
            body = (
                '<tptz:GotoHomePosition xmlns:tptz="http://www.onvif.org/ver20/ptz/wsdl">'
                '<tptz:ProfileToken>Profile_0</tptz:ProfileToken></tptz:GotoHomePosition>'
            )
            await _call(self._session, self._url, body, self._auth)
            return
        if self._stop:
            body = (
                '<tptz:Stop xmlns:tptz="http://www.onvif.org/ver20/ptz/wsdl">'
                '<tptz:ProfileToken>Profile_0</tptz:ProfileToken>'
                '<tptz:PanTilt>true</tptz:PanTilt></tptz:Stop>'
            )
            await _call(self._session, self._url, body, self._auth)
            return
        # A button press is momentary in Home Assistant. Use a stronger,
        # longer pulse so horizontal movement is clearly visible.
        body = (
            '<tptz:ContinuousMove xmlns:tptz="http://www.onvif.org/ver20/ptz/wsdl">'
            '<tptz:ProfileToken>Profile_0</tptz:ProfileToken>'
            '<tptz:Velocity><tt:PanTilt xmlns:tt="http://www.onvif.org/ver10/schema" '
            f'x="{self._pan * 0.75:.3f}" y="{self._tilt * 0.75:.3f}"/></tptz:Velocity>'
            '</tptz:ContinuousMove>'
        )
        await _call(self._session, self._url, body, self._auth)
        await asyncio.sleep(0.8)
        await LscPtzButton._stop_command(self._session, self._url, self._auth)

    @staticmethod
    async def _stop_command(session, url, auth):
        body = (
            '<tptz:Stop xmlns:tptz="http://www.onvif.org/ver20/ptz/wsdl">'
            '<tptz:ProfileToken>Profile_0</tptz:ProfileToken>'
            '<tptz:PanTilt>true</tptz:PanTilt></tptz:Stop>'
        )
        await _call(session, url, body, auth)
