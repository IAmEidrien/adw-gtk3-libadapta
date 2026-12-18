# SPDX-License-Identifier: LGPL-2.1-or-later
"""Produce a compact image and log representation for visual review."""
import argparse
import base64
from pathlib import Path
from PIL import Image, ImageDraw

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('artifacts', type=Path)
parser.add_argument('output', type=Path)
args = parser.parse_args()
shots = sorted(path for path in args.artifacts.rglob('*.png')
               if path.name not in ('contact-sheet.png',))
if not shots:
    parser.exit(1, 'No captures to review\n')
width, height, columns = 325, 224, 3
sheet = Image.new('RGB', (width * columns, height * ((len(shots) + columns - 1) // columns)), '#202024')
draw = ImageDraw.Draw(sheet)
for index, path in enumerate(shots):
    col, row = index % columns, index // columns
    x, y = col * width, row * height
    draw.text((x + 6, y + 5), str(path.relative_to(args.artifacts).with_suffix('')), fill='white')
    with Image.open(path) as image:
        image.thumbnail((width - 12, height - 26))
        sheet.paste(image, (x + 6, y + 23))
sheet.save(args.output, 'JPEG', quality=82)
encoded = base64.b64encode(args.output.read_bytes()).decode()
for i in range(0, len(encoded), 3000):
    print('THEME_SHEET ' + encoded[i:i+3000])
