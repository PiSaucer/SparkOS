"""Offline Kano Content compatibility for SunQuestOS.

Bundled content is loaded directly by the original applications.
Optional downloadable content packs are not yet supported.

This module never connects to Kano servers.
"""


class ContentManager:

    @classmethod
    def from_local(cls):
        return cls()

    def list_local_objects(self, spec=None):
        """No optional content packs are currently installed."""
        return []
