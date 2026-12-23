"""Account and local activity in the original Profile window."""
import subprocess
from pathlib import Path

from gi.repository import Gtk
from kano.utils import read_json
from kano_profile.apps import get_app_data_dir
from kano_profile.badges import calculate_kano_level, count_badges, count_completed_challenges
from kano_profile.paths import app_profiles_file
from sunquestos_core.accounts import change_display_name, identity, password, validate_login


def creations():
    for app, rules in read_json(app_profiles_file).items():
        if not rules.get("ext") or not rules.get("dir"):
            continue
        folder = (Path(get_app_data_dir(app)) if rules["dir"] == "kanoprofile"
                  else Path.home() / rules["dir"])
        for item in sorted(folder.glob("*." + rules["ext"])):
            if item.is_file():
                yield f"{app}   ·   {item.name}"


class AccountScreen:
    def __init__(self, win):
        self.win = win
        username, name = identity()
        panel = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        panel.get_style_context().add_class("learner_account")
        panel.set_border_width(24)
        panel.set_size_request(700, 450)
        level, _, xp = calculate_kano_level()
        earned, locked = count_badges()
        total = earned["badges"] + locked["badges"]
        stats = Gtk.Label(label=f"Level {level}    •    {xp} XP    •    "
                            f"{count_completed_challenges()} challenges    •    "
                            f"{earned['badges']} of {total} badges")
        stats.get_style_context().add_class("account_stats")
        panel.add(stats)
        self.status = Gtk.Label(xalign=0, wrap=True, max_width_chars=65)

        def row(label, value, action, callback):
            box = Gtk.Box(spacing=10)
            title = Gtk.Label(label=label, xalign=0, width_chars=15)
            title.get_style_context().add_class("account_heading")
            box.add(title)
            field = Gtk.Entry(text=value)
            box.pack_start(field, True, True, 0)
            button = Gtk.Button(label=action)
            button.connect("clicked", self.run, lambda: callback(field.get_text()))
            box.add(button)
            panel.add(box)

        row("Display name", name, "Save name", self.save)
        row("Linux login", username, "Plan rename", self.plan)
        actions = Gtk.Box(spacing=12, homogeneous=True)
        win.password_button = Gtk.Button(label="Change password")
        win.password_button.connect("clicked", self.run, password)
        actions.add(win.password_button)
        reset = Gtk.Button(label="Administrator reset")
        reset.connect("clicked", self.run, lambda: password(reset=True))
        actions.add(reset)
        panel.add(actions)
        panel.add(self.status)
        heading = Gtk.Label(label="Local creations", xalign=0)
        heading.get_style_context().add_class("account_heading")
        panel.add(heading)
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scroll.add(Gtk.Label(label="\n".join(creations()) or "No local projects yet.",
                             xalign=0, yalign=0, selectable=True, wrap=True))
        panel.pack_start(scroll, True, True, 0)
        win.pack_in_main_content(panel)
        win.show_all()

    def run(self, button, action):
        try:
            self.status.set_text(action() or "Follow the prompts in the terminal.")
        except subprocess.CalledProcessError:
            self.status.set_text("Name change cancelled or denied.")
        except (ValueError, OSError) as error:
            self.status.set_text(str(error))

    def save(self, value):
        change_display_name(value)
        self.win.menu_bar.home_button.title_label.set_text(identity()[1][:12])
        return "Display name saved."

    def plan(self, value):
        validate_login(value)
        return (f"Login available. Sign out of all sessions first. A separate administrator "
                f"must migrate {identity()[0]} to {value}. See docs/learner-experience.md.")
