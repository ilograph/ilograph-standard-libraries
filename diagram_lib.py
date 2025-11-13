"""Reusable functions for generating diagrams from `aws.ilograph`."""
from pathlib import Path
import yaml
from urllib.parse import quote

WP = Path(__file__).resolve().parent
SRC = WP / "aws.ilograph"
OUT_SVG = WP / "diagram.svg"
OUT_PNG = WP / "diagram.png"

# Icon base URL (can be overridden)
ICON_BASE_URL = "https://www.ilograph.com/icons"


def load_resources(path=SRC):
    doc = yaml.safe_load(path.read_text())
    resources = doc.get("resources", []) if isinstance(doc, dict) else []
    mapping = [r for r in resources if isinstance(r, dict)]
    return mapping


def color_of(r, fallback="#CCCCCC"):
    if not r:
        return fallback
    return r.get("color") or r.get("backgroundColor") or fallback


def subtitle_of(r):
    if not r:
        return ""
    return r.get("subtitle") or ""


def make_svg_for(region, services, instances, out_svg_path=OUT_SVG):
    w, h = 1200, 700
    rx = 12
    svg = []
    svg.append(f"<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}' viewBox='0 0 {w} {h}'>")
    svg.append("<defs><style>text{font-family:Arial,Helvetica,sans-serif;font-size:14px;} .title{font-weight:700;font-size:16px}</style></defs>")

    # Region box (outer)
    r_x, r_y, r_w, r_h = 40, 40, w - 80, h - 80
    r_col = color_of(region, "#E6F7EC")
    svg.append(f"<rect x='{r_x}' y='{r_y}' width='{r_w}' height='{r_h}' rx='{rx}' fill='{r_col}' stroke='#666' stroke-width='2' />")
    svg.append(f"<text x='{r_x+16}' y='{r_y+28}' class='title'>Region: {subtitle_of(region) or region.get('name','Region')}</text>")

    # Services (stacked)
    s_start_x = r_x + 40
    s_start_y = r_y + 60
    s_gap_y = 240
    for idx, s in enumerate(services[:3]):
        s_x = s_start_x
        s_y = s_start_y + idx * s_gap_y
        s_w = r_w - 160
        s_h = 180
        s_col = color_of(s, "#FAFAFA")
        name = s.get('name') if isinstance(s, dict) else 'Service'
        svg.append(f"<rect x='{s_x}' y='{s_y}' width='{s_w}' height='{s_h}' rx='{rx}' fill='{s_col}' stroke='#444' stroke-width='1.5' />")
        svg.append(f"<text x='{s_x+12}' y='{s_y+26}' class='title'>Service: {subtitle_of(s) or name}</text>")

        # Instances inside this service
        insts = instances[idx*3:(idx+1)*3]
        inst_start_x = s_x + 20
        inst_y = s_y + 50
        inst_w = 220
        inst_h = 90
        inst_gap_x = 260
        for jdx, inst in enumerate(insts):
            i_x = inst_start_x + jdx * inst_gap_x
            i_col = color_of(inst, "#FFFFFF")
            i_name = inst.get('name') if isinstance(inst, dict) else 'Instance'
            svg.append(f"<rect x='{i_x}' y='{inst_y}' width='{inst_w}' height='{inst_h}' rx='8' fill='{i_col}' stroke='#333' stroke-width='1' />")
            svg.append(f"<text x='{i_x+12}' y='{inst_y+30}'>Instance: {subtitle_of(inst) or i_name}</text>")
            svg.append(f"<line x1='{i_x+10}' y1='{inst_y-8}' x2='{i_x+10}' y2='{s_y+30}' stroke='#444' stroke-dasharray='4 3' />")

    svg.append("</svg>")
    out_svg_path.write_text('\n'.join(svg))
    return out_svg_path
