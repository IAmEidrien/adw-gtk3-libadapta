# SPDX-License-Identifier: LGPL-2.1-or-later
"""Validate the installed hooks and byte-compare the upstream theme files."""
import argparse
from pathlib import Path


def inventory(root):
    return {path.relative_to(root): path.read_bytes() for path in root.rglob('*') if path.is_file()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('themes', type=Path)
    parser.add_argument('upstream_themes', type=Path)
    args = parser.parse_args()
    installed = inventory(args.themes)
    baseline = inventory(args.upstream_themes)
    for path, content in baseline.items():
        if installed.get(path) != content:
            raise SystemExit(f'Upstream installed file changed: {path}')

    extra = set(installed) - baseline.keys()
    expected = set()
    for variant in ('adw-gtk3', 'adw-gtk3-dark'):
        shared = Path(variant, 'adw-compat-1.5')
        expected.update(shared / name for name in ('widgets.css', 'palette-light.css', 'palette-dark.css'))
        for hook, resource in (('libadwaita-1.5', 'Adwaita'), ('libadapta-1.5', 'Adapta')):
            for entry, override in (('base.css', 'widgets.css'), ('defaults-light.css', 'palette-light.css'),
                                    ('defaults-dark.css', 'palette-dark.css')):
                path = Path(variant, hook, entry)
                expected.add(path)
                wrapper = installed.get(path, b'').decode()
                if f'resource:///org/gnome/{resource}/styles/{entry}' not in wrapper:
                    raise SystemExit(f'Missing native resource import: {path}')
                if f'../adw-compat-1.5/{override}' not in wrapper or shared / override not in extra:
                    raise SystemExit(f'Missing shared override: {path}')
    if extra != expected:
        raise SystemExit(f'Unexpected compatibility install contents: {sorted(extra ^ expected)}')
    print(f'Upstream installed files byte-identical: {len(baseline)}; compatibility files: {len(extra)}')


if __name__ == '__main__':
    main()
