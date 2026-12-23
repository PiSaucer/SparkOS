# Copyright (C) 2015 Kano Computing Ltd.
# License: GNU GPL v2
#
# Modernized for SunQuestOS and Python 3.
# Preserves the original Kano internationalization API.

import builtins
import gettext

REGISTERED_DOMAINS = set()
DOMAINS_TO_REGISTER = []
CURRENT_TRANSLATION = None


def deferred_translation(msg):
    if isinstance(msg, bytes):
        return msg.decode("utf-8")
    return str(msg)


def translation_stub(msg):
    return deferred_translation(msg)


def install(app, locale_dir=None):
    global CURRENT_TRANSLATION

    builtins.N_ = deferred_translation

    CURRENT_TRANSLATION = gettext.translation(
        app,
        localedir=locale_dir,
        fallback=True,
    )

    CURRENT_TRANSLATION.install(names=["ngettext"])

    REGISTERED_DOMAINS.clear()

    for domain, directory in DOMAINS_TO_REGISTER:
        register_domain(domain, directory)

    return CURRENT_TRANSLATION


def register_domain(domain, locale_dir=None):
    entry = (domain, locale_dir)

    if entry not in DOMAINS_TO_REGISTER:
        DOMAINS_TO_REGISTER.append(entry)

    if CURRENT_TRANSLATION is None:
        return

    if entry in REGISTERED_DOMAINS:
        return

    translation = gettext.translation(
        domain,
        localedir=locale_dir,
        fallback=True,
    )

    CURRENT_TRANSLATION.add_fallback(translation)
    REGISTERED_DOMAINS.add(entry)


def get_current_translation():
    return CURRENT_TRANSLATION


# Provide translations before an application explicitly
# installs its own translation domain.
if not hasattr(builtins, "_"):
    builtins._ = translation_stub

if not hasattr(builtins, "N_"):
    builtins.N_ = deferred_translation

if not hasattr(builtins, "ngettext"):
    builtins.ngettext = gettext.ngettext
