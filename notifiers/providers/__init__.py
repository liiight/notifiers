from .dingtalk import DingTalk
from .email import SMTP
from .gmail import Gmail
from .icloud import iCloud
from .join import Join
from .mailgun import MailGun
from .notify import Notify
from .pagerduty import PagerDuty
from .pushbullet import Pushbullet
from .pushover import Pushover
from .simplepush import SimplePush
from .slack import Slack
from .statuspage import Statuspage
from .telegram import Telegram
from .twilio import Twilio
from .victorops import VictorOps
from .wxpusher import WxPusher
from .zulip import Zulip

__all__ = [
    "SMTP",
    "DingTalk",
    "Gmail",
    "Join",
    "MailGun",
    "Notify",
    "PagerDuty",
    "Pushbullet",
    "Pushover",
    "SimplePush",
    "Slack",
    "Statuspage",
    "Telegram",
    "Twilio",
    "VictorOps",
    "WxPusher",
    "Zulip",
    "iCloud",
]

_all_providers = {
    "pushover": Pushover,
    "simplepush": SimplePush,
    "slack": Slack,
    "email": SMTP,
    "dingtalk": DingTalk,
    "gmail": Gmail,
    "icloud": iCloud,
    "telegram": Telegram,
    "pushbullet": Pushbullet,
    "join": Join,
    "zulip": Zulip,
    "twilio": Twilio,
    "pagerduty": PagerDuty,
    "mailgun": MailGun,
    "statuspage": Statuspage,
    "victorops": VictorOps,
    "notify": Notify,
    "wxpusher": WxPusher,
}
