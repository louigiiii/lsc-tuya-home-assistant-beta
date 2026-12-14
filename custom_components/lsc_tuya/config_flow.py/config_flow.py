from __future__ import annotations

import voluptuous as vol
from aiohttp import ClientError
from homeassistant import config_entries
from homeassistant.const import CONF_HOST, CONF_PASSWORD, CONF_PORT, CONF_USERNAME
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import DEFAULT_ONVIF_PORT, DEFAULT_RTSP_PORT, DOMAIN


class LscTuyaConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            host = user_input[CONF_HOST]
            port = user_input[CONF_PORT]
            url = f"http://{host}:{port}/onvif/device_service"
            body = (
                '<?xml version="1.0" encoding="UTF-8"?>'
                '<s:Envelope xmlns:s="http://www.w3.org/2003/05/soap-envelope">'
                '<s:Body><tds:GetDeviceInformation '
                'xmlns:tds="http://www.onvif.org/ver10/device/wsdl"/>'
                '</s:Body></s:Envelope>'
            )
            try:
                session = async_get_clientsession(self.hass)
                async with session.post(
                    url, data=body,
                    headers={"Content-Type": "application/soap+xml; charset=utf-8"},
                    auth=(user_input.get(CONF_USERNAME), user_input.get(CONF_PASSWORD))
                    if user_input.get(CONF_USERNAME) else None,
                    timeout=8,
                ) as response:
                    if response.status >= 400:
                        raise ClientError()
                    xml = await response.text()
                if "GetDeviceInformationResponse" not in xml:
                    raise ClientError()
            except (ClientError, TimeoutError):
                errors["base"] = "cannot_connect"
            else:
                await self.async_set_unique_id(f"lsc_tuya_{host}")
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=f"LSC Camera ({host})",
                    data={
                        CONF_HOST: host,
                        CONF_PORT: port,
                        "rtsp_port": user_input["rtsp_port"],
                        CONF_USERNAME: user_input.get(CONF_USERNAME, ""),
                        CONF_PASSWORD: user_input.get(CONF_PASSWORD, ""),
                    },
                )

        schema = vol.Schema(
            {
                vol.Required(CONF_HOST): str,
                vol.Required(CONF_PORT, default=DEFAULT_ONVIF_PORT): int,
                vol.Required("rtsp_port", default=DEFAULT_RTSP_PORT): int,
                vol.Optional(CONF_USERNAME, default=""): str,
                vol.Optional(CONF_PASSWORD, default=""): str,
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)
