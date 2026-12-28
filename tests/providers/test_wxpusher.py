import json
import logging
from unittest.mock import patch

import pytest
import requests

from notifiers.exceptions import BadArguments, NotificationError

provider = "wxpusher"
TOKEN = "SPT_example"
ACCEPTED = {"code": 1000, "success": True, "data": [{"code": 1000}]}


@pytest.fixture
def post():
    with patch("notifiers.providers.wxpusher.requests.post") as mock:
        mock.return_value.status_code = 200
        mock.return_value.json.return_value = ACCEPTED
        yield mock


def test_simple_push(provider, post, monkeypatch, caplog):
    monkeypatch.setenv("NOTIFIERS_WXPUSHER_SPT", TOKEN)
    message = 'Training finished\n模型 "A" 🎉'
    with caplog.at_level(logging.DEBUG, logger="notifiers"):
        result = provider.notify(message=message, title="Report", raise_on_errors=True)
    post.assert_called_once_with(
        "https://wxpusher.zjiecode.com/api/send/message/simple-push",
        json={"spt": TOKEN, "contentType": 1, "content": f"Report\n\n{message}"},
        timeout=(5, 20),
        allow_redirects=False,
    )
    assert result.ok
    assert result.data == {"title": "Report", "message": message}
    assert result.response is None
    assert TOKEN not in caplog.text
    assert "Training finished" not in caplog.text


def test_provider_cli(cli_runner, monkeypatch, post):
    monkeypatch.setenv("JOB_WXPUSHER_SPT", TOKEN)
    result = cli_runner(["--env-prefix", "JOB_", "wxpusher", "notify", "--title", "Build"], input="Finished")
    assert result.exit_code == 0
    assert TOKEN not in result.output
    assert post.call_args.kwargs["json"] == {"spt": TOKEN, "contentType": 1, "content": "Build\n\nFinished"}


def test_explicit_token_wins(provider, monkeypatch, post):
    monkeypatch.setenv("NOTIFIERS_WXPUSHER_SPT", "SPT_other")
    provider.notify(spt=TOKEN, message="Ready")
    assert post.call_args.kwargs["json"] == {"spt": TOKEN, "contentType": 1, "content": "Ready"}


@pytest.mark.parametrize(
    "data",
    [
        {"message": "text"},
        {"spt": TOKEN},
        {"message": "text", "spt": "not a personal token"},
        {"message": "text", "spt": TOKEN + " "},
        {"message": " \n", "spt": TOKEN},
        {"message": "text", "spt": TOKEN, "unexpected": True},
    ],
)
def test_bad_arguments(provider, post, data, caplog):
    with caplog.at_level(logging.DEBUG, logger="notifiers"), pytest.raises(BadArguments) as caught:
        provider.notify(**data)
    assert caught.value.data is None
    assert caught.value.__context__ is None
    assert TOKEN not in repr(caught.value.errors)
    assert TOKEN not in str(caught.value)
    assert TOKEN not in caplog.text
    post.assert_not_called()


@pytest.mark.parametrize(
    ("body", "reason"),
    [
        ([], "Invalid"),
        ({"code": "1000"}, "Invalid"),
        ({"code": 1001, "msg": TOKEN}, "request (code 1001)"),
        (dict(ACCEPTED, success=False), "request"),
        ({"code": 1000}, "one WxPusher recipient"),
        ({"code": 1000, "data": []}, "one WxPusher recipient"),
        ({"code": 1000, "data": [{"code": 1000}, {"code": 1000}]}, "one WxPusher recipient"),
        ({"code": 1000, "data": [None]}, "Invalid"),
        ({"code": 1000, "data": [{"code": "1000"}]}, "Invalid"),
        ({"code": 1000, "data": [{"code": 1000, "success": False}]}, "recipient"),
        ({"code": 1000, "data": [{"code": 1001, "status": TOKEN}]}, "recipient (code 1001)"),
    ],
)
def test_rejected_result(provider, post, body, reason):
    post.return_value.json.return_value = body
    result = provider.notify(message="Done", spt=TOKEN)
    assert not result.ok
    assert reason in result.errors[0]
    with pytest.raises(NotificationError) as caught:
        result.raise_on_errors()
    assert TOKEN not in repr(caught.value)
    assert TOKEN not in caught.value.data.values()
    assert caught.value.response is None


def test_redirect(provider, post):
    post.return_value.status_code = 307
    with pytest.raises(NotificationError, match="HTTP 307"):
        provider.notify(message="Done", spt=TOKEN, raise_on_errors=True)
    post.return_value.json.assert_not_called()


def test_invalid_json(provider, post):
    post.return_value.json.side_effect = json.JSONDecodeError("Invalid", TOKEN, 0)
    with pytest.raises(NotificationError, match="Invalid WxPusher JSON"):
        provider.notify(message="Done", spt=TOKEN, raise_on_errors=True)


def test_timeout(provider, post):
    post.side_effect = requests.Timeout(TOKEN)
    result = provider.notify(message="Done", spt=TOKEN)
    assert result.errors == ["WxPusher request failed"]
    post.assert_called_once()
