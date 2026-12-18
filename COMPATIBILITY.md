# Versioned theme compatibility

The Meson install adds `libadwaita-1.5` and `libadapta-1.5` to both existing
theme directories. The files in those hooks import each library's own
`base.css` and light/dark defaults from its GResource namespace. One shared
overlay per theme directory supplies the remaining differences. Native
controls, focus rules, symbolic assets and widgets that are already styled
correctly inherit the original library implementation. GTK's regular
`gtk-3.0` and `gtk-4.0` files are built and installed by upstream's targets.

The color generator translates the named palette in adw-gtk3's bundled
modern GTK4 stylesheet at Meson configuration time. It preserves color aliases,
converts modern RGB syntax for GTK 4.14, and uses the upstream GTK3 port's
mixing ratios for relative OKLab semantic colors. It flags unsupported palette
changes and changes to the modern control dimensions carried by the overlay.
The overlay adapts window shadows and corners, decoration button geometry,
navigation section spacing, menu scrollbar geometry, and the newer tinted
destructive buttons. Existing switch,
focus, hover, selected, and disabled states come from the imported base.

High Contrast uses the library's own high-contrast and palette resources.
The versioned hooks require builds that look up those exact folder names.
Early Mint builds that only look for `libadwaita-1.0`, unmodified upstream
libadwaita, and other libadwaita major/minor theme hooks are outside these
two compatibility targets. XDG user-local installations work when the app can
read the chosen data directory.

## Validation

The [visual workflow](.github/workflows/validate-compat.yml) builds the theme
and compares all pre-existing installed files against the upstream merge base
byte for byte. Its native application probes launch the GNOME Settings Mouse &
Touchpad panel, a deliberately matching controls window, Mint's libadwaita
demo and the XApp project's Python libadapta example. They use private D-Bus
and X11 sessions, real GTK allocations and actual library providers. Probes
switch theme and appearance inside a mapped window, check both high-contrast
palettes, exercise a menu, keyboard focus, an entry and a switch, and reject
CSS and asset errors. The runs publish screenshots and allocation reports
from 100% and 200% GTK scaling. The matrix uses GNOME Settings 46.7 with
stock and Mint-patched libadwaita 1.5.0, GNOME Settings 50.3 with libadwaita
1.9.1, and the XApp example with libadapta 1.5.0. The shared controls
had the same logical header, switch row, entry and button heights in both
library generations. The installed package comparison found 124 unchanged
upstream files and 18 new compatibility files.
[Initial application captures and probe results](https://github.com/IAmEidrien/adw-gtk3-libadapta/actions/runs/50245430175)

GTK CSS cannot supply widgets, layout changes or font metrics from a newer
application or GTK version. Changes such as newer Settings sidebar structure,
application-specific spacing, font defaults and layouts remain dependent on
the installed app and toolkit. The visual setup measures integer GTK scaling
in X11. It does not establish integration with a particular Wayland compositor,
monitor scaling setup or Flatpak runtime.

## Upstream synchronization

The sync workflow checks `lassekongo83/adw-gtk3` `main` weekly and can also be
run manually from the Actions tab on this fork's `main` branch. The publication
job pushes a normal merge commit only after the matching tree passes packaging
and both patched-library native probes. It has separate write permissions and
does not run candidate build or test scripts. A concurrent change to the fork
head causes the run to stop.

Conflicts, overlapping versioned hooks, unsupported palette/geometry changes,
and failed validation stop publication with a failing check. Branch rules or
GitHub workflow-write permissions may also reject the final push. Review
the reported change and merge it manually if appropriate. If
upstream adds equivalent support, first decide which implementation should
own the hook. A run with an already-merged upstream head records that it is
synchronized.
