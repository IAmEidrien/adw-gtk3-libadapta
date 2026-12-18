# SPDX-License-Identifier: LGPL-2.1-or-later
"""Exercise an equivalent set of live GTK4 widgets with either library."""
import argparse
import json
from importlib import import_module
import os
from pathlib import Path
import sys
import traceback

import gi

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('library', choices=('Adw', 'Adap'))
parser.add_argument('case', choices=('baseline', 'themed', 'contrast'))
parser.add_argument('version', type=int)
parser.add_argument('report', type=Path)
args = parser.parse_args()
gi.require_version('Gtk', '4.0')
gi.require_version(args.library, '1')
from gi.repository import Gio, GLib, Gtk
Adw = import_module(f'gi.repository.{args.library}')

application = Adw.Application(application_id='org.example.ThemeProbe',
                              flags=Gio.ApplicationFlags.NON_UNIQUE)
desktop = Gio.Settings.new('org.gnome.desktop.interface')
stage = []
exit_code = 0


def activated(app):
    manager = Adw.StyleManager.get_default()
    window = Adw.ApplicationWindow(application=app, title='Adwaita style probe')
    window.set_default_size(550, 425)
    gtk_settings = Gtk.Settings.get_default()
    gtk_settings.props.gtk_decoration_layout = ':minimize,maximize,close'
    view = Adw.ToolbarView()
    header = Adw.HeaderBar()
    view.add_top_bar(header)
    menu = Gtk.MenuButton(icon_name='open-menu-symbolic', tooltip_text='Options')
    entries = Gio.Menu()
    entries.append('Toggle sample', 'app.sample')
    menu.set_menu_model(entries)
    header.pack_start(menu)
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18,
                  margin_top=24, margin_bottom=24, margin_start=24, margin_end=24)
    box.append(Gtk.Label(label='Appearance and interaction', css_classes=['title-2'], xalign=0))
    rows = Gtk.ListBox(selection_mode=Gtk.SelectionMode.NONE, css_classes=['boxed-list'])
    switched = Adw.SwitchRow(title='Animations', subtitle='A native switch and preference row')
    rows.append(switched)
    entry = Adw.EntryRow(title='Search phrase', text='Adwaita')
    rows.append(entry)
    disabled = Adw.ActionRow(title='Unavailable option', sensitive=False)
    disabled.add_suffix(Gtk.Image.new_from_icon_name('dialog-information-symbolic'))
    rows.append(disabled)
    box.append(rows)
    buttons = Gtk.Box(spacing=8)
    normal = Gtk.Button(label='Normal')
    suggested = Gtk.Button(label='Suggested', css_classes=['suggested-action'])
    destructive = Gtk.Button(label='Destructive', css_classes=['destructive-action'])
    for button in (normal, suggested, destructive):
        buttons.append(button)
    buttons.append(Gtk.CheckButton(label='Selected', active=True))
    box.append(buttons)
    slider = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 1)
    slider.set_value(43)
    box.append(slider)
    view.set_content(box)
    window.set_content(view)

    action = Gio.SimpleAction.new('sample', None)
    action.connect('activate', lambda *_: switched.set_active(not switched.get_active()))
    app.add_action(action)
    window.present()
    measurements = {}
    expected_scale = int(os.environ.get('GDK_SCALE', '1'))
    initial_scheme = Adw.ColorScheme.FORCE_DARK if os.environ.get('PROBE_DARK') == '1' else Adw.ColorScheme.FORCE_LIGHT
    manager.set_color_scheme(initial_scheme)

    def colors():
        context = window.get_style_context()
        result = {}
        for key in ('window_bg_color', 'headerbar_bg_color', 'sidebar_bg_color', 'accent_bg_color'):
            found, value = context.lookup_color(key)
            assert found, f'{key} missing'
            result[key] = [round(getattr(value, name) * 255) for name in ('red', 'green', 'blue')]
        return result

    def measure():
        return {'window': [window.get_width(), window.get_height()], 'header': header.get_height(),
                'row': switched.get_height(), 'entry': entry.get_height(), 'button': normal.get_height(),
                'scale': window.get_scale_factor(), 'high_contrast': manager.get_high_contrast(),
                'colors': colors()}

    def inspect():
        assert Adw.get_minor_version() == args.version, 'unexpected library version'
        assert window.get_scale_factor() == expected_scale
        assert manager.get_high_contrast() == (args.case == 'contrast')
        assert all(widget.get_width() > 0 and widget.get_height() > 0
                   for widget in (header, switched, entry, normal, slider)), 'unallocated control'
        switched.set_active(False)
        action.activate(None)
        assert switched.get_active()
        entry.set_text('Keyboard focus')
        assert entry.get_text() == 'Keyboard focus'
        menu.popup()
        assert menu.get_popover().get_visible()
        menu.popdown()
        normal.grab_focus()
        assert normal.has_focus()
        entry.set_text('Adwaita')
        normal.set_focus_on_click(True)
        measurements['initial'] = measure()
        if args.case == 'themed':
            namespace = 'Adwaita' if args.library == 'Adw' else 'Adapta'
            for asset in ('check-symbolic.svg', 'dash-symbolic.svg', 'devel-symbolic.svg'):
                data = Gio.resources_lookup_data(f'/org/gnome/{namespace}/styles/assets/{asset}',
                                                 Gio.ResourceLookupFlags.NONE)
                assert data.get_size() > 0
            assert colors()['window_bg_color'] == ([34, 34, 38] if manager.get_dark() else [250, 250, 251])
            # Switch theme name and color scheme through the live Settings
            # loader with the same window and resource providers still active.
            desktop.set_string('gtk-theme', 'Adwaita')
            manager.set_color_scheme(Adw.ColorScheme.FORCE_LIGHT)
            return True
        if args.case == 'contrast':
            expected = [36, 36, 36] if manager.get_dark() else [250, 250, 250]
            assert colors()['window_bg_color'] == expected, 'expected the native high-contrast palette'
        return False

    def dispatch():
        global exit_code
        try:
            if not stage:
                stage.append('initial')
                if inspect():
                    return GLib.SOURCE_CONTINUE
            elif stage[-1] == 'initial':
                assert colors()['window_bg_color'] == [250, 250, 250], 'live reset to native light failed'
                measurements['native-light'] = measure()
                desktop.set_string('gtk-theme', 'adw-gtk3-dark')
                manager.set_color_scheme(Adw.ColorScheme.FORCE_DARK)
                stage.append('dark')
                return GLib.SOURCE_CONTINUE
            elif stage[-1] == 'dark':
                assert colors()['window_bg_color'] == [34, 34, 38], 'live switch to fork dark failed'
                measurements['fork-dark'] = measure()
                desktop.set_string('gtk-theme', os.environ['PROBE_THEME'])
                manager.set_color_scheme(initial_scheme)
                stage.append('restored')
                return GLib.SOURCE_CONTINUE
            measurements['final'] = measure()
            assert measurements['initial']['colors'] == measurements['final']['colors']
            measurements['library'] = f'{Adw.get_major_version()}.{Adw.get_minor_version()}.{Adw.get_micro_version()}'
            args.report.write_text(json.dumps(measurements, indent=2) + '\n')
        except Exception:
            traceback.print_exc()
            exit_code = 1
            app.quit()
        return GLib.SOURCE_REMOVE

    GLib.timeout_add(250, dispatch)


application.connect('activate', activated)
status = application.run([])
sys.exit(exit_code or status)
