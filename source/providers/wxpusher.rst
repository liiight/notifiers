WxPusher
--------

Simple Push sends a plain text message to one recipient. Generate a personal
Simple Push Token (SPT) in WxPusher and set it as the environment variable
``NOTIFIERS_WXPUSHER_SPT`` in your local shell or job's secret store.
An application token cannot be used here. Keep the SPT out of source code,
command history and logs.

Both examples below send a real notification when configured. Run one and
check your device before adding the call to a scheduled job.

.. code-block:: python

    from notifiers import get_notifier

    provider = get_notifier("wxpusher")
    provider.notify(title="Model training", message="Epoch 12 of 12 completed.", raise_on_errors=True)

.. code-block:: console

    $ notifiers wxpusher notify "Epoch 12 of 12 completed." --title "Model training"

The optional title appears above the message. Only include text suitable for
the recipient. The provider checks both the request status and the result
for the recipient. A successful response means WxPusher accepted the request.
It cannot confirm receipt on a device.

Use ``Response.ok`` and ``Response.errors`` or enable ``raise_on_errors``.
The provider omits the SPT from ``Response.data`` and leaves
``Response.response`` unset because the underlying HTTP request contains the token.

Arguments:

.. provider-arguments:: wxpusher
