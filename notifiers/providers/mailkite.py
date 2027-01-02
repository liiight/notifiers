from __future__ import annotations

from pydantic import Field, model_validator
from pydantic_core import PydanticCustomError

from ..core import Provider, Response
from ..models import Email, OneOrMore, SchemaModel, Url
from ..utils import requests

_EMAIL_LIST_DESCRIPTION = 'Email address of the recipient(s). Example: "Bob <bob@host.com>".'


class MailKiteAttachment(SchemaModel):
    filename: str = Field(description="Name of the attachment file")
    content: str | None = Field(None, description="Base64 encoded content of the attachment")
    content_type: str | None = Field(None, alias="contentType", description="MIME type of the attachment")
    url: Url | None = Field(None, description="URL to fetch the attachment from")

    @model_validator(mode="after")
    def _check_content_or_url(self):
        if not (self.is_set("content") or self.is_set("url")):
            raise PydanticCustomError("required_argument", "Need either 'content' or 'url'")
        return self


class MailKiteSchema(SchemaModel):
    api_key: str = Field(description="MailKite API key")
    from_: Email = Field(alias="from", description="Sender email address on a verified domain")
    to: OneOrMore[Email] = Field(description=_EMAIL_LIST_DESCRIPTION)
    subject: str | None = Field(None, description="Message subject")
    message: str | None = Field(None, description="Body of the message (text version)")
    html: str | None = Field(None, description="Body of the message (HTML version)")
    cc: OneOrMore[Email] | None = Field(None, description=_EMAIL_LIST_DESCRIPTION)
    bcc: OneOrMore[Email] | None = Field(None, description=_EMAIL_LIST_DESCRIPTION)
    reply_to: Email | None = Field(None, alias="replyTo", description="Reply-to email address")
    headers: dict[str, str] | None = Field(None, description="Custom headers to add to the message")
    attachments: list[MailKiteAttachment] | None = Field(None, description="Files to attach to the message")

    @model_validator(mode="after")
    def _check_required(self):
        if not (self.is_set("message") or self.is_set("html")):
            raise PydanticCustomError("required_argument", 'Need either "message" or "html"')
        return self


class MailKite(Provider):
    """Send emails via MailKite"""

    base_url = "https://api.mailkite.dev/v1/send"
    site_url = "https://mailkite.dev"
    name = "mailkite"

    schema_model = MailKiteSchema

    def _prepare_data(self, data: dict) -> dict:
        if data.get("message") is not None:
            data["text"] = data.pop("message")
        return data

    def _send_notification(self, data: dict) -> Response:
        api_key = data.pop("api_key")
        headers = {"Authorization": f"Bearer {api_key}"}
        response, errors = requests.post(self.base_url, json=data, headers=headers)
        if errors and response is not None:
            error = self._error_message(response)
            if error:
                errors = [error]
        return self.create_response(data, response, errors)

    @staticmethod
    def _error_message(response) -> str | None:
        try:
            body = response.json()
        except ValueError:
            return None
        if not isinstance(body, dict):
            return None
        error = body.get("error") or body.get("message")
        while isinstance(error, dict):
            error = error.get("message") or error.get("error")
        return str(error) if error else None
