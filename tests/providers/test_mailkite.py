import json
from types import SimpleNamespace

import pytest
import requests

from notifiers.core import FAILURE_STATUS, SUCCESS_STATUS
from notifiers.exceptions import BadArguments, NotificationError

provider = "mailkite"


@pytest.fixture
def sent(monkeypatch):
    """Intercept HTTP calls, returning a configurable response without hitting the network"""
    calls = []
    state = {"status_code": 200, "body": {"id": "msg_123", "status": "queued"}}

    def fake_request(_self, method, url, **kwargs):
        calls.append({"method": method, "url": url, "kwargs": kwargs})
        response = requests.Response()
        response.status_code = state["status_code"]
        response.reason = "OK" if state["status_code"] < 400 else "Error"
        response.url = url
        body = state["body"]
        if isinstance(body, str):
            response._content = body.encode()
            response.headers["Content-Type"] = "text/plain"
        else:
            response._content = json.dumps(body).encode()
            response.headers["Content-Type"] = "application/json"
        return response

    monkeypatch.setattr(requests.Session, "request", fake_request)
    return SimpleNamespace(calls=calls, state=state)


class TestMailKite:
    def test_metadata(self, provider):
        assert provider.metadata == {
            "base_url": "https://api.mailkite.dev/v1/send",
            "site_url": "https://mailkite.dev",
            "name": "mailkite",
        }

    def test_send_success(self, provider, sent):
        rsp = provider.notify(
            api_key="mk_secret",
            **{"from": "sender@example.com"},
            to="user@example.com",
            subject="Hello",
            message="Hi there",
        )

        assert rsp.status == SUCCESS_STATUS
        assert rsp.errors is None
        assert rsp.response.json() == {"id": "msg_123", "status": "queued"}
        assert "api_key" not in rsp.data

        assert len(sent.calls) == 1
        call = sent.calls[0]
        assert call["method"] == "post"
        assert call["url"] == "https://api.mailkite.dev/v1/send"
        assert call["kwargs"]["headers"] == {"Authorization": "Bearer mk_secret"}
        assert call["kwargs"]["json"] == {
            "from": "sender@example.com",
            "to": "user@example.com",
            "subject": "Hello",
            "text": "Hi there",
        }

    def test_send_all_options(self, provider, sent):
        data = {
            "api_key": "mk_secret",
            "from": "sender@example.com",
            "to": ["one@example.com", "two@example.com"],
            "cc": "cc@example.com",
            "bcc": ["bcc1@example.com", "bcc2@example.com"],
            "subject": "Subject",
            "message": "Plain body",
            "html": "<b>HTML body</b>",
            "replyTo": "reply@example.com",
            "headers": {"X-Custom": "value"},
            "attachments": [
                {"filename": "hello.txt", "content": "aGVsbG8=", "contentType": "text/plain"},
                {"filename": "invoice.pdf", "url": "https://example.com/invoice.pdf"},
            ],
        }

        rsp = provider.notify(**data)

        assert rsp.status == SUCCESS_STATUS
        assert sent.calls[0]["kwargs"]["json"] == {
            "from": "sender@example.com",
            "to": ["one@example.com", "two@example.com"],
            "cc": "cc@example.com",
            "bcc": ["bcc1@example.com", "bcc2@example.com"],
            "subject": "Subject",
            "text": "Plain body",
            "html": "<b>HTML body</b>",
            "replyTo": "reply@example.com",
            "headers": {"X-Custom": "value"},
            "attachments": [
                {"filename": "hello.txt", "content": "aGVsbG8=", "contentType": "text/plain"},
                {"filename": "invoice.pdf", "url": "https://example.com/invoice.pdf"},
            ],
        }

    def test_html_only_and_python_field_name(self, provider, sent):
        rsp = provider.notify(
            api_key="mk_secret",
            from_="sender@example.com",
            to="user@example.com",
            html="<p>Only HTML</p>",
        )

        assert rsp.status == SUCCESS_STATUS
        assert sent.calls[0]["kwargs"]["json"] == {
            "from": "sender@example.com",
            "to": "user@example.com",
            "html": "<p>Only HTML</p>",
        }

    @pytest.mark.parametrize(
        ("data", "message"),
        [
            ({}, "'api_key' is a required property"),
            ({"api_key": "mk_secret"}, "'from' is a required property"),
            ({"api_key": "mk_secret", "from": "sender@example.com"}, "'to' is a required property"),
            (
                {"api_key": "mk_secret", "from": "sender@example.com", "to": "user@example.com"},
                'Need either "message" or "html"',
            ),
        ],
    )
    def test_missing_required(self, data, message, provider, sent):
        with pytest.raises(BadArguments, match=message):
            provider.notify(**data)
        assert not sent.calls

    @pytest.mark.parametrize(
        "data",
        [
            {"to": "not-an-email", "message": "Hi"},
            {"attachments": [{"filename": "empty.txt"}]},
            {"attachments": [{"content": "aGVsbG8="}]},
        ],
    )
    def test_invalid_arguments(self, data, provider, sent):
        full_data = {"api_key": "mk_secret", "from": "sender@example.com", "to": "user@example.com", "message": "Hi"}
        full_data.update(data)
        with pytest.raises(BadArguments):
            provider.notify(**full_data)
        assert not sent.calls

    def test_environment_variables(self, provider, sent, monkeypatch):
        monkeypatch.setenv("NOTIFIERS_MAILKITE_API_KEY", "mk_env")
        monkeypatch.setenv("NOTIFIERS_MAILKITE_FROM", "sender@example.com")
        monkeypatch.setenv("NOTIFIERS_MAILKITE_TO", "user@example.com")
        monkeypatch.setenv("NOTIFIERS_MAILKITE_MESSAGE", "From env")

        rsp = provider.notify()

        assert rsp.status == SUCCESS_STATUS
        assert sent.calls[0]["kwargs"]["json"] == {
            "from": "sender@example.com",
            "to": "user@example.com",
            "text": "From env",
        }

    @pytest.mark.parametrize(
        ("status_code", "body", "error"),
        [
            (401, {"error": "Invalid API key"}, "Invalid API key"),
            (422, {"message": "Sender domain is not verified"}, "Sender domain is not verified"),
            (429, {"error": {"message": "Rate limit exceeded"}}, "Rate limit exceeded"),
            (500, "Internal Server Error", "Internal Server Error"),
        ],
    )
    def test_api_error(self, provider, sent, status_code, body, error):
        sent.state["status_code"] = status_code
        sent.state["body"] = body

        rsp = provider.notify(
            api_key="mk_secret",
            **{"from": "sender@example.com"},
            to="user@example.com",
            message="Hi",
        )

        assert rsp.status == FAILURE_STATUS
        assert rsp.ok is False
        assert rsp.errors == [error]
        assert rsp.response.status_code == status_code

    def test_raise_on_errors(self, provider, sent):
        sent.state["status_code"] = 401
        sent.state["body"] = {"error": "Invalid API key"}

        with pytest.raises(NotificationError, match="Invalid API key"):
            provider.notify(
                api_key="mk_secret",
                **{"from": "sender@example.com"},
                to="user@example.com",
                message="Hi",
                raise_on_errors=True,
            )
