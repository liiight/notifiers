MailKite
--------
Send notification via `MailKite <https://mailkite.dev>`_

.. code-block:: python

    >>> from notifiers import get_notifier
    >>> mailkite = get_notifier('mailkite')
    >>> mailkite.notify(from_='hello@mydomain.com', to='foo@bar.baz', api_key='SECRET', message='Hi!')

Arguments:

.. provider-arguments:: mailkite
