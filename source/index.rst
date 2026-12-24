.. notifiers documentation master file, created by
   sphinx-quickstart on Thu Aug 10 18:14:08 2017.
   You can adapt this file completely to your liking, but it should at least
   contain the root `toctree` directive.

Welcome to Notifiers documentation!
=====================================

Got an app or service and you want to enable your users to use notifications with their provider of choice? Working on a script and you want to receive notification based on its output? You don't need to implement a solution yourself, or use individual provider libs. A one stop shop for all notification providers with a unified and simple interface.

Click for a list of currently supported :ref:`providers`.
See latest changes in :ref:`changelog`.

Advantages
----------
- Spend your precious time on your own code base, instead of chasing down 3rd party provider APIs. That's what we're here for!
- With a minimal set of well known and stable dependencies (`requests <https://pypi.org/project/requests/>`_, `pydantic <https://pypi.org/project/pydantic/>`_ and `click <https://pypi.org/project/click/>`_) you're better off than installing 3rd party SDKs.
- A unified interface means that you already support any new providers that will be added, no more work needed!
- Thorough testing means protection against any breaking API changes. We make sure your code your notifications will always get delivered!

Installation
------------
Requires Python 3.10 or newer.

As a library, add it to your project with `uv <https://docs.astral.sh/uv/>`_:

.. code-block:: console

    $ uv add notifiers

To use the CLI, run it with ``uvx`` without installing anything:

.. code-block:: console

    $ uvx notifiers --help

See :ref:`installation` for more options (``uv tool install``, pip, homebrew, Docker with ``ghcr.io/liiight/notifiers``).


.. _email-example:

Basic Usage
-----------

Use the settings from your SMTP provider. This example uses STARTTLS on port 587. Replace the host, credentials, sender, and recipient with your own values.

.. code-block:: bash

    export NOTIFIERS_EMAIL_HOST=smtp.example.com
    export NOTIFIERS_EMAIL_PORT=587
    export NOTIFIERS_EMAIL_TLS=true
    export NOTIFIERS_EMAIL_USERNAME=sender@example.com
    export NOTIFIERS_EMAIL_PASSWORD=YOUR_SMTP_PASSWORD

.. code-block:: python

    >>> from notifiers import get_notifier, notify
    >>> email = get_notifier('email')
    >>> email.required
    {'required': ['message', 'to']}
    >>> addresses = {'from_': 'sender@example.com', 'to': 'recipient@example.com'}
    >>> email.notify(message='Hello from Python', **addresses)
    <Response,provider=Email,status=Success, errors=None>
    >>> notify('email', message='Hello from Python', **addresses)
    <Response,provider=Email,status=Success, errors=None>

From CLI
--------

.. code-block:: bash

    uvx notifiers email notify --from sender@example.com --to recipient@example.com "Hello"

Or, after ``uv tool install notifiers``:

.. code-block:: bash

    notifiers email notify --from sender@example.com --to recipient@example.com "Hello"

Docker can use the same settings:

.. code-block:: bash

    docker run --rm \
      -e NOTIFIERS_EMAIL_HOST -e NOTIFIERS_EMAIL_PORT -e NOTIFIERS_EMAIL_TLS \
      -e NOTIFIERS_EMAIL_USERNAME -e NOTIFIERS_EMAIL_PASSWORD \
      ghcr.io/liiight/notifiers email notify --from sender@example.com --to recipient@example.com "Hello"

As a logger
-----------

Send error notifications using the same SMTP settings:

.. code-block:: python

    >>> import logging
    >>> from notifiers.logging import NotificationHandler
    >>> log = logging.getLogger(__name__)
    >>> defaults = {'from_': 'sender@example.com', 'to': 'recipient@example.com'}
    >>> handler = NotificationHandler('email', defaults=defaults)
    >>> handler.setLevel(logging.ERROR)
    >>> log.addHandler(handler)
    >>> log.error('A background job failed')

Documentation
-------------

.. toctree::
   :maxdepth: 2
   :caption: Contents:

   changelog
   migration
   about
   installation
   usage
   CLI
   Logger

Providers documentation
-----------------------

.. toctree::

  providers/index

API documentation
-----------------

.. toctree::

   api/index

Development documentation
-------------------------

Notifiers uses `uv <https://docs.astral.sh/uv/>`_

.. code-block:: bash

   $ uv sync && uv run pytest

To build the documentation:

.. code-block:: bash

   $ uv run --group docs sphinx-build -W -b html source docs/_build

.. toctree::
   :maxdepth: 1

   releasing

Donations
---------

If you like this and want to buy me a cup of coffee, please click the donation button above or click this `link <https://paypal.me/notifiers>`_ ☕


**Indices and tables**

* :ref:`genindex`
* :ref:`modindex`
* :ref:`search`