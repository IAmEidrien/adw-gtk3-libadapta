<div align="center">
  
# adw-gtk3-libadapta
A fork of [adw-gtk3](https://github.com/lassekongo83/adw-gtk3) with versioned theme support for Linux Mint's patched libadwaita 1.5 and libadapta 1.5, based on [libadwaita](https://gnome.pages.gitlab.gnome.org/libadwaita/).

<sup>*This port does not claim to be a 100% look-a-like of libadwaita. There are some limitations to what GTK3 can do.*</sup>

</div>

<p align="center">
  <a href="#how-to-use">How To Use</a> •
  <a href="#customization">Customization</a> •
  <a href="#related-projects">Related Projects</a> •
  <a href="#credits">Credits</a>
</p>

<div align="center">

| Light theme | Dark theme |
|:-----------:|:----------:|
| ![adw-gtk3-light](images/preview-light.png?raw=true) | ![adw-gtk3-dark](images/preview-dark.png?raw=true) |

<sup>*Wallpapers: [here](https://i.imgur.com/kU8D1nV.png) and [here](https://old.reddit.com/r/wallpaper/comments/1f8hlcr/wavy_mountain_3840x2160/)*</sup>

</div>

<div align="center">
  
## How to Use

</div>

This fork installs both `adw-gtk3` and `adw-gtk3-dark`. Each includes shared
modern Adwaita colors and widget refinements for **libadapta 1.5** and **Linux
Mint's patched libadwaita 1.5** that reads the `libadwaita-1.5` theme directory.
These hooks work on Linux distributions that ship those library builds.
Unmodified GNOME libadwaita continues using its built-in stylesheet.
High Contrast uses each library's native style.

Install Git, Meson 1.3.2 or newer, Ninja, Python 3 and Dart Sass, with the
`sass` executable on your PATH. Then install into your account's data directory.

```sh
git clone https://github.com/IAmEidrien/adw-gtk3-libadapta.git
cd adw-gtk3-libadapta
meson setup build --prefix "$HOME/.local" --datadir "${XDG_DATA_HOME:-$HOME/.local/share}"
meson install -C build
```

Select **adw-gtk3** or **adw-gtk3-dark** in your desktop's GTK theme settings.
Choose the system light or dark appearance separately so applications using
the library's system color scheme pick up the corresponding palette.

To update from the checkout, run:

```sh
git pull --ff-only
meson install -C build
```

Both commands work without administrator privileges. Sandboxed applications
must have access to the installed theme and use a supported library build.
The original upstream GTK3 and regular GTK4 assets still ship with the theme.
See [upstream adw-gtk3](https://github.com/lassekongo83/adw-gtk3) for its
distribution packages and [compatibility notes](COMPATIBILITY.md) for the
versioned hooks and validation.

<div align="center">

## Customization
Adw-gtk3 and libadwaita can be customized with GTK named colors. See [adw-colors](https://github.com/lassekongo83/adw-colors) for more info.

<sub>If you want to change the accent color for most applications in GNOME 47 or later, you can use a small CLI program [accent-color-changer](https://github.com/lassekongo83/adw-colors/tree/main/scripts/accent-color-change).</sub>

![adw-gtk3-customized](images/preview-customized.png?raw=true)

<sup>*Wallpaper: [here](https://i.imgur.com/ZbyNlmh.png)* | *Customization: [Peninsula-dark](https://github.com/lassekongo83/adw-colors/tree/main/themes/Peninsula-dark)*</sup>

</div>

<div align="center">

## Related Projects

</div>

<div align="center">

| Software | URL |
|:---|:---|
| GTK2 | https://github.com/eylles/adw-gtk2-colorizer |
| Gimp 3 | https://github.com/dp0sk/adw-gimp3 |
| KDE | https://github.com/nukusaba/Libadwaita-KDE/ |
| Kvantum | https://github.com/GabePoel/KvLibadwaita |
| Firefox | https://github.com/rafaelmardojai/firefox-gnome-theme |
| Thunderbird | https://github.com/rafaelmardojai/thunderbird-gnome-theme |
| Steam | https://github.com/tkashkin/Adwaita-for-Steam |
| VSCode | https://github.com/piousdeer/vscode-adwaita |
| Discord | https://github.com/ricewind012/discord-gnome-theme |
| Obsidian | https://github.com/birneee/obsidian-adwaita-theme |
| xfwm4 | https://github.com/FabianOvrWrt/adw-xfwm4 |

</div>

<div align="center">

## Credits

</div>

Special thanks to:

* [@Pryka](https://github.com/Pryka) (Flatpak)
* [@solopasha](https://github.com/solopasha) (Fedora)
* [@dusansimic](https://github.com/dusansimic) (AUR)
* [@julianfairfax](https://github.com/julianfairfax)
