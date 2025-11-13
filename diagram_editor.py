"""Diagram editor library for creating and manipulating custom diagrams."""
import json
from pathlib import Path
from typing import List, Dict, Any

WP = Path(__file__).resolve().parent
DIAGRAMS_DIR = WP / "custom_diagrams"
DIAGRAMS_DIR.mkdir(exist_ok=True)


def save_diagram(name: str, data: Dict[str, Any]) -> Dict[str, Any]:
    """Save a custom diagram to disk."""
    path = DIAGRAMS_DIR / f"{name}.json"
    with open(path, "w") as f:
        json.dump(data, f, indent=2)
    return {"status": "saved", "name": name, "path": str(path)}


def load_diagram(name: str) -> Dict[str, Any]:
    """Load a custom diagram from disk."""
    path = DIAGRAMS_DIR / f"{name}.json"
    if not path.exists():
        return {}
    with open(path) as f:
        return json.load(f)


def list_diagrams() -> List[str]:
    """List all saved custom diagrams."""
    return [p.stem for p in DIAGRAMS_DIR.glob("*.json")]


def delete_diagram(name: str) -> Dict[str, Any]:
    """Delete a custom diagram."""
    path = DIAGRAMS_DIR / f"{name}.json"
    if path.exists():
        path.unlink()
        return {"status": "deleted", "name": name}
    return {"error": "not found"}


def export_diagram_svg(data: Dict[str, Any]) -> str:
    """Convert diagram data to SVG."""
    shapes = data.get("shapes", [])
    w, h = 1200, 700
    svg = []
    svg.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">')
    svg.append('<defs><style>text{font-family:Arial;font-size:14px} .shape-label{font-weight:700}</style></defs>')
    
    # Draw shapes
    for shape in shapes:
        s_type = shape.get("type", "rect")
        x, y = shape.get("x", 0), shape.get("y", 0)
        w_s, h_s = shape.get("width", 100), shape.get("height", 60)
        color = shape.get("color", "#CCCCCC")
        label = shape.get("label", "")
        
        if s_type == "rect":
            svg.append(f'<rect x="{x}" y="{y}" width="{w_s}" height="{h_s}" rx="8" fill="{color}" stroke="#333" stroke-width="2" />')
        elif s_type == "circle":
            cx, cy = x + w_s / 2, y + h_s / 2
            r = min(w_s, h_s) / 2
            svg.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}" stroke="#333" stroke-width="2" />')
        elif s_type == "diamond":
            points = f"{x + w_s/2},{y} {x + w_s},{y + h_s/2} {x + w_s/2},{y + h_s} {x},{y + h_s/2}"
            svg.append(f'<polygon points="{points}" fill="{color}" stroke="#333" stroke-width="2" />')
        
        # Add label
        if label:
            svg.append(f'<text x="{x + w_s/2}" y="{y + h_s/2 + 5}" text-anchor="middle" class="shape-label">{label}</text>')
    
    # Draw connectors
    for conn in data.get("connectors", []):
        x1, y1 = conn.get("x1", 0), conn.get("y1", 0)
        x2, y2 = conn.get("x2", 0), conn.get("y2", 0)
        svg.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#666" stroke-width="2" />')
    
    svg.append('</svg>')
    return '\n'.join(svg)
