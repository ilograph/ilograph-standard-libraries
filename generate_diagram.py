#!/usr/bin/env python3
"""CLI wrapper around `diagram_lib` to produce SVG/PNG files."""
import argparse
import sys
from pathlib import Path

from diagram_lib import load_resources, make_svg_for

WP = Path(__file__).resolve().parent
OUT_SVG = WP / "diagram.svg"
OUT_PNG = WP / "diagram.png"


def find_by_name(mapping, name):
    for r in mapping:
        if r.get('name') == name:
            return r
    return None


def main():
    parser = argparse.ArgumentParser(description='Generate diagram from aws.ilograph')
    parser.add_argument('--png', action='store_true', help='also produce PNG (requires cairosvg)')
    parser.add_argument('--max-services', type=int, default=3)
    parser.add_argument('--max-instances', type=int, default=9)
    args = parser.parse_args()

    mapping = load_resources()

    region = find_by_name(mapping, 'Region') or {'name': 'Region', 'subtitle': 'Region'}

    # choose services and instances heuristically
    services = []
    svc = find_by_name(mapping, 'Service')
    if svc:
        services.append(svc)
    for r in mapping:
        if len(services) >= args.max_services:
            break
        n = r.get('name', '')
        if n in ('Service', 'Region', 'AWS Instance'):
            continue
        if '::' in n or (n.isalpha() and n[0].isupper()):
            services.append(r)
    if not services:
        services = [{'name': 'Service', 'subtitle': 'AWS Service'}]

    instances = []
    inst = find_by_name(mapping, 'AWS Instance')
    if inst:
        instances.append(inst)
    for r in mapping:
        if len(instances) >= args.max_instances:
            break
        n = r.get('name', '')
        if n in ('Region', 'Service'):
            continue
        if 'Instance' in n or 'Server' in n or '::' in n:
            instances.append(r)
    while len(instances) < args.max_instances:
        instances.append({'name': 'AWS Instance', 'subtitle': 'Instance'})

    out_svg = make_svg_for(region, services, instances, out_svg_path=OUT_SVG)
    print(f'Wrote {out_svg}')

    if args.png:
        try:
            import cairosvg
            cairosvg.svg2png(url=str(out_svg), write_to=str(OUT_PNG))
            print(f'Wrote {OUT_PNG}')
        except Exception as e:
            print('PNG conversion failed:', e, file=sys.stderr)


if __name__ == '__main__':
    main()
