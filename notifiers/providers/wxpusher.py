from __future__ import annotations

import requests
from pydantic import ConfigDict, Field, ValidationError

from ..core import Provider, Response
from ..exceptions import BadArguments
from ..models import SchemaModel
from ..models.base import format_validation_error, validation_errors


class WxPusherSchema(SchemaModel):
    model_config = ConfigDict(hide_input_in_errors=True)

    spt: str = Field(pattern=r"^SPT_[A-Za-z0-9_-]+$", repr=False, description="Personal Simple Push Token")
    message: str = Field(pattern=r"\S", description="Plain text message")
    title: str | None = Field(None, description="Optional first line of the message")


def _error(result: object, scope: str) -> str | None:
    code = result.get("code") if isinstance(result, dict) else None
    if type(code) is not int:
        return f"Invalid WxPusher {scope} result"
    if code != 1000 or result.get("success", True) is not True:
        return f"WxPusher rejected the {scope} (code {code})"
    return None


def _response_error(response: requests.Response) -> str | None:
    if response.status_code != 200:
        return f"WxPusher returned HTTP {response.status_code}"
    try:
        result = response.json()
    except (ValueError, RecursionError):
        return "Invalid WxPusher JSON response"
    if error := _error(result, "request"):
        return error
    # Simple Push accepts a single token. A successful request can still report a failed recipient.
    recipients = result.get("data")
    if not isinstance(recipients, list) or len(recipients) != 1:
        return "Expected one WxPusher recipient result"
    return _error(recipients[0], "recipient")


class WxPusher(Provider):
    """Send a plain text notification to one WxPusher user via Simple Push."""

    name = "wxpusher"
    site_url = "https://wxpusher.zjiecode.com/?utm_source=notifiers&utm_medium=integration&utm_campaign=notifiers-home&utm_content=guide-home"
    base_url = "https://wxpusher.zjiecode.com/api/send/message/simple-push"
    schema_model = WxPusherSchema

    def _process_data(self, **data) -> dict:
        # The shared defaults and environment merge helpers debug-log both dictionaries.
        # This schema has no aliases or non-null defaults. Explicit arguments still win.
        environs = self._get_environs(data.pop("env_prefix", None))
        try:
            model = self.schema_model.model_validate(environs | data)
        except ValidationError as exc:
            error = BadArguments(format_validation_error(exc), provider=self.name, errors=validation_errors(exc))
        else:
            return model.model_dump(exclude_none=True)
        # Raise outside the handler so the original input isn't retained via exception chaining.
        raise error

    def _send_notification(self, data: dict) -> Response:
        message = data["message"]
        if data.get("title"):
            message = f"{data['title']}\n\n{message}"
        payload = {"spt": data.pop("spt"), "content": message, "contentType": 1}

        # Avoid logging the JSON payload or retaining the token in response.request.body.
        try:
            response = requests.post(self.base_url, json=payload, timeout=(5, 20), allow_redirects=False)
        except requests.RequestException:
            return self.create_response(data, errors=["WxPusher request failed"])

        error = _response_error(response)
        return self.create_response(data, errors=[error] if error else None)
