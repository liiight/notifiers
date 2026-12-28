![Full logo](https://raw.githubusercontent.com/liiight/notifiers/main/assets/images/circle_full_logo.png)

[![Tests](https://img.shields.io/github/actions/workflow/status/liiight/notifiers/pythonpackage.yml?branch=main&label=tests&style=flat-square)](https://github.com/liiight/notifiers/actions/workflows/pythonpackage.yml?query=branch%3Amain) [![PyPi version](https://img.shields.io/pypi/v/notifiers?style=flat-square&cacheSeconds=3600)](https://pypi.org/project/notifiers/) [![Supported Python versions](https://img.shields.io/pypi/pyversions/notifiers?style=flat-square&cacheSeconds=3600)](https://pypi.org/project/notifiers/) [![License](https://img.shields.io/pypi/l/notifiers.svg?style=flat-square) ](https://choosealicense.com/licenses) [![Status](https://img.shields.io/pypi/status/notifiers.svg?style=flat-square) ](https://pypi.org/project/notifiers/) [![Docker image](https://img.shields.io/badge/ghcr.io-liiight%2Fnotifiers-blue?logo=docker&logoColor=white&style=flat-square)](https://github.com/liiight/notifiers/pkgs/container/notifiers) [![RTD](https://img.shields.io/readthedocs/notifiers.svg?style=flat-square) ](https://readthedocs.org/projects/notifiers/badge/?version=latest) [![Paypal](https://img.shields.io/badge/Donate-PayPal-green.svg?style=flat-square) ](https://paypal.me/notifiers) [![PyPI Downloads](https://static.pepy.tech/personalized-badge/notifiers?period=total&units=INTERNATIONAL_SYSTEM&left_color=GREY&right_color=GREEN&left_text=downloads)](https://pepy.tech/projects/notifiers)
[![pre-commit](https://img.shields.io/badge/pre--commit-enabled-brightgreen?logo=pre-commit&logoColor=white)](https://github.com/pre-commit/pre-commit)
[![X (formerly Twitter) Follow](https://img.shields.io/twitter/follow/liiight?style=social)](https://twitter.com/liiight)


See [changelog](http://notifiers.readthedocs.io/en/latest/changelog.html) for recent changes

Got an app or service, and you want to enable your users to use notifications with their provider of choice? Working on a script and you want to receive notification based on its output? You don't need to implement a solution yourself, or use individual provider libs. A one stop shop for all notification providers with a unified and simple interface.

# Supported providers


[Pushover](https://pushover.net/), [SimplePush](https://simplepush.io/), [Slack](https://api.slack.com/), [Gmail](https://www.google.com/gmail/about/), Email (SMTP), [Telegram](https://telegram.org/), [Pushbullet](https://www.pushbullet.com), [Join](https://joaoapps.com/join/), [Zulip](https://zulipchat.com/), [Twilio](https://www.twilio.com/), [Pagerduty](https://www.pagerduty.com), [Mailgun](https://www.mailgun.com/), [StatusPage.io](https://statuspage.io), [iCloud](https://www.icloud.com/mail), [VictorOps (Splunk)](https://www.splunk.com/en_us/investor-relations/acquisitions/splunk-on-call.html), [Notify](https://github.com/K0IN/Notify), [WxPusher](source/providers/wxpusher.rst)

# Advantages

-   Spend your precious time on your own code base, instead of chasing down 3rd party provider APIs. That's what we're here for!
-   With a minimal set of well known and stable dependencies ([requests](https://pypi.org/project/requests/), [pydantic](https://pypi.org/project/pydantic/) and [click](https://pypi.org/project/click/)) you're better off than installing 3rd party SDKs.
-   A unified interface means that you already support any new providers that will be added, no more work needed!
-   Thorough testing means protection against any breaking API changes. We make sure your code your notifications will always get delivered!

# Installation

Requires Python 3.10 or newer.

As a library, add it to your project with [uv](https://docs.astral.sh/uv/):
```
$ uv add notifiers
```

To use the CLI, run it with `uvx` without installing anything:
```
$ uvx notifiers --help
```
Or install the `notifiers` command once:
```
$ uv tool install notifiers
```

Via pip:
```
$ pip install notifiers
```
Via homebrew:
```
$ brew install notifiers
```
Or run the CLI with Docker:

```sh
docker run --rm ghcr.io/liiight/notifiers --help
```

# Basic Usage

Use the settings from your SMTP provider. This example uses STARTTLS on port 587. Replace the host, credentials, sender, and recipient with your own values.

```sh
export NOTIFIERS_EMAIL_HOST=smtp.example.com
export NOTIFIERS_EMAIL_PORT=587
export NOTIFIERS_EMAIL_TLS=true
export NOTIFIERS_EMAIL_USERNAME=sender@example.com
export NOTIFIERS_EMAIL_PASSWORD=YOUR_SMTP_PASSWORD
```

```python
>>> from notifiers import get_notifier, notify
>>> email = get_notifier('email')
>>> email.required
{'required': ['message', 'to']}
>>> addresses = {'from_': 'sender@example.com', 'to': 'recipient@example.com'}
>>> email.notify(message='Hello from Python', **addresses)
<Response,provider=Email,status=Success, errors=None>
>>> notify('email', message='Hello from Python', **addresses)
<Response,provider=Email,status=Success, errors=None>
```

If you know the provider ahead of time, you can import its class directly.

```python
>>> from notifiers.providers import SMTP
>>> email = SMTP()
```

# From CLI

```sh
uvx notifiers email notify --from sender@example.com --to recipient@example.com "Hello"
```

Or, after `uv tool install notifiers`:

```sh
notifiers email notify --from sender@example.com --to recipient@example.com "Hello"
```

Docker can use the same settings:

```sh
docker run --rm \
  -e NOTIFIERS_EMAIL_HOST -e NOTIFIERS_EMAIL_PORT -e NOTIFIERS_EMAIL_TLS \
  -e NOTIFIERS_EMAIL_USERNAME -e NOTIFIERS_EMAIL_PASSWORD \
  ghcr.io/liiight/notifiers email notify --from sender@example.com --to recipient@example.com "Hello"
```

# As a logger

Send error notifications using the same SMTP settings:

```python
>>> import logging
>>> from notifiers.logging import NotificationHandler
>>> log = logging.getLogger(__name__)
>>> defaults = {'from_': 'sender@example.com', 'to': 'recipient@example.com'}
>>> handler = NotificationHandler('email', defaults=defaults)
>>> handler.setLevel(logging.ERROR)
>>> log.addHandler(handler)
>>> log.error('A background job failed')
```

# Mentions

- Mentioned in [Python Bytes](https://pythonbytes.fm/episodes/show/67/result-of-moving-python-to-github) podcast

# Road map

-   Many more providers!
-   Low level providers (Amazon SNS, Google FCM, OS Toast messages) via `extra` dependencies

See [Docs](http://notifiers.readthedocs.io/) for more information

# Donations

If you like this and want to buy me a cup of coffee, please click the donation button above or click this [link](https://paypal.me/notifiers) ☕

# Code of Conduct

Everyone interacting in the Notifiers project's codebases, issue trackers and chat rooms is expected to follow the [PyPA Code of Conduct.](https://www.pypa.io/en/latest/code-of-conduct/)
