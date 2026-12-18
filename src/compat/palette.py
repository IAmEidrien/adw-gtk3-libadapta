# SPDX-License-Identifier: LGPL-2.1-or-later
"""Translate the vendored modern palette to GTK 4.14 named-color syntax."""
import argparse
import re
from pathlib import Path

DEFINITION = r"@define-color\s+(\w+)\s+([^;{}]+);"
DARK_BLOCK = rf"@media\s*\(prefers-color-scheme:\s*dark\)\s*\{{\s*((?:{DEFINITION}\s*)+)\}}"
RELATIVE = re.compile(r"oklab\(from\s+@(\w+)\s+(?:min\(l,\s*0\.5\)|max\(l,\s*0\.85\))\s+a\s+b\)")
RGB = re.compile(r"rgb\(\s*(\d+)\s+(\d+)\s+(\d+)\s*/\s*(\d+(?:\.\d+)?)%\s*\)", re.I)
LITERAL = re.compile(r"(?:#[0-9a-f]{3,8}|@[\w]+|white|black|transparent)", re.I)
REQUIRED = {
    'accent_bg_color', 'accent_fg_color', 'accent_color', 'window_bg_color', 'window_fg_color',
    'view_bg_color', 'view_fg_color', 'headerbar_bg_color', 'headerbar_fg_color',
    'headerbar_backdrop_color', 'sidebar_bg_color', 'sidebar_fg_color', 'sidebar_backdrop_color',
    'secondary_sidebar_bg_color', 'card_bg_color', 'card_fg_color', 'dialog_bg_color',
    'popover_bg_color', 'shade_color', 'scrollbar_outline_color',
}

# These sizes are applied in widgets.css. A changed modern selector or
# dimension needs visual review even when new colors translate automatically.
GEOMETRY = {
    'windowcontrols > button > image': 'padding: 4px',
    'headerbar.default-decoration windowcontrols > button > image': 'padding: 3px',
    'popover.menu scrollbar.vertical > range > trough > slider': 'min-height: 26px',
}


def legacy_color(value, mode):
    if LITERAL.fullmatch(value):
        return value
    match = RGB.fullmatch(value)
    if match:
        red, green, blue, alpha = match.groups()
        return f'rgba({red}, {green}, {blue}, {float(alpha) / 100:g})'
    match = RELATIVE.fullmatch(value)
    if match:
        base, = match.groups()
        # GTK 4.14 has no relative OKLab colors. Like upstream's GTK3 theme,
        # preserve the relationship to the accent instead of baking in blue.
        tint = 'black, 0.17' if mode == 'light' else 'white, 0.40'
        return f'mix(@{base}, {tint})'
    raise ValueError(f'unsupported color expression {value!r}')


def generate(css, tweaks, mode):
    for selector, declaration in GEOMETRY.items():
        pattern = rf'(?:^|[}}])\s*{re.escape(selector)}\s*\{{([^{{}}]*)\}}'
        if not any(declaration + ';' in rule for rule in re.findall(pattern, css, re.M)):
            raise ValueError(f'upstream geometry changed for {selector}: review widgets.css')

    # Modern Adwaita defines its named palette before the CSS variable
    # aliases. Refuse a changed structure instead of guessing which theme
    # mode a later declaration belongs to.
    preamble = re.split(r':root\s*\{\s*--standalone-color-oklab\s*:', css, maxsplit=1)
    if len(preamble) != 2:
        raise ValueError('upstream named palette moved or changed format')
    dark = list(re.finditer(DARK_BLOCK, preamble[0]))
    if len(dark) != 1:
        raise ValueError('expected one upstream dark named palette')
    light_css = preamble[0][:dark[0].start()] + preamble[0][dark[0].end():]
    values = dict(re.findall(DEFINITION, light_css))
    if mode == 'dark':
        values.update(re.findall(DEFINITION, dark[0][1]))
    accents = dict(re.findall(DEFINITION, tweaks))
    for key in ('accent_bg_color', 'accent_fg_color'):
        if key not in values and key in accents:
            values[key] = accents[key]
    missing = REQUIRED - values.keys()
    if missing:
        raise ValueError(f'missing upstream palette roles: {", ".join(sorted(missing))}')
    source = '/* Generated from upstream adw-gtk3’s bundled GTK4 palette. */\n'
    return source + ''.join(
        f'@define-color {key} {legacy_color(value.strip(), mode)};\n'
        for key, value in values.items()
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('light', 'dark'))
    parser.add_argument('palette', type=Path)
    parser.add_argument('tweaks', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    try:
        css = generate(args.palette.read_text(), args.tweaks.read_text(), args.mode)
    except ValueError as error:
        parser.exit(1, f'Compatibility palette needs review: {error}\n')
    args.output.write_text(css)


if __name__ == '__main__':
    main()
