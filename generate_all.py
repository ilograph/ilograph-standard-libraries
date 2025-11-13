#!/usr/bin/env python3
"""Generate per-service diagrams and a combined PDF.

This script will create `diagrams/` with one PNG per service and a
combined `diagrams/all_diagrams.pdf`.
"""
from pathlib import Path
from diagram_lib import load_resources, make_svg_for
import cairosvg
from PIL import Image

WP = Path(__file__).resolve().parent
OUT_DIR = WP / "diagrams"
OUT_DIR.mkdir(exist_ok=True)


def svg_to_png(svg_path, png_path):
    cairosvg.svg2png(url=str(svg_path), write_to=str(png_path))


def generate():
    mapping = load_resources()
    region = next((r for r in mapping if r.get('name') == 'Region'), {'name':'Region','subtitle':'Region'})

    # find service-like entries (heuristic)
    services = []
    for r in mapping:
        n = r.get('name','')
        if n in ('Region','Service','AWS Instance'):
            continue
        if '::' in n or (n.isalpha() and n[0].isupper()):
            services.append(r)
    if not services:
        services = [{'name':'Service','subtitle':'AWS Service'}]

    png_paths = []
    # generate one diagram per service
    for idx, s in enumerate(services[:6]):
        # instances for this service
        instances = []
        # pick up to 3 instances after this service in the list
        start = mapping.index(s) if s in mapping else 0
        for r in mapping[start+1:]:
            if len(instances) >= 3:
                break
            instances.append(r)
        # pad
        while len(instances) < 3:
            instances.append({'name':'AWS Instance','subtitle':'Instance'})

        svg_path = OUT_DIR / f"diagram_service_{idx+1}.svg"
        png_path = OUT_DIR / f"diagram_service_{idx+1}.png"
        make_svg_for(region, [s], instances, out_svg_path=svg_path)
        svg_to_png(svg_path, png_path)
        png_paths.append(png_path)

    # combine PNGs into PDF
    imgs = [Image.open(p).convert('RGB') for p in png_paths]
    if imgs:
        pdf_path = OUT_DIR / "all_diagrams.pdf"
        imgs[0].save(pdf_path, save_all=True, append_images=imgs[1:])
        print('Wrote', pdf_path)


if __name__ == '__main__':
    generate()
