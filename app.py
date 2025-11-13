#!/usr/bin/env python3
"""Interactive web app for the ilograph-standard-libraries workspace.

Features:
- Simple web UI to send natural-language requests.
- Rule-based NL parsing with optional OpenAI fallback (set OPENAI_API_KEY).
- Endpoints to list resources and trigger diagram generation.
- Diagram editor with drag-and-drop, custom shapes, and connectors.
"""
import os
import subprocess
import json
from pathlib import Path
from typing import List

from fastapi import FastAPI, Request, Form, BackgroundTasks
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from diagram_editor import save_diagram, load_diagram, list_diagrams, delete_diagram, export_diagram_svg

try:
    import openai
    OPENAI_AVAILABLE = True
except Exception:
    OPENAI_AVAILABLE = False

WP = Path(__file__).resolve().parent
SRC = WP / "aws.ilograph"
DIAGRAM_SVG = WP / "diagram.svg"
DIAGRAM_PNG = WP / "diagram.png"

app = FastAPI(title="Ilograph Interactive UI")
templates = Jinja2Templates(directory=str(WP / "templates"))
app.mount("/static", StaticFiles(directory=str(WP / "static")), name="static")
app.mount("/diagrams", StaticFiles(directory=str(WP / "diagrams")), name="diagrams")


def load_resources() -> List[dict]:
    import yaml
    doc = yaml.safe_load(SRC.read_text())
    resources = doc.get("resources", []) if isinstance(doc, dict) else []
    return [r for r in resources if isinstance(r, dict)]


def generate_diagram(png: bool = False):
    """Run the generator script to (re)create diagram files."""
    cmd = ["python3", str(WP / "generate_diagram.py")]
    if png:
        cmd.append("--png")
    subprocess.run(cmd, check=False)


def call_openai(prompt: str) -> str:
    if not (OPENAI_AVAILABLE and os.environ.get("OPENAI_API_KEY")):
        return ""  # caller will fallback
    openai.api_key = os.environ.get("OPENAI_API_KEY")
    try:
        system = """You are an assistant for AWS Ilograph diagrams. Help users query resources, generate diagrams,
and manage the aws.ilograph library. Keep responses concise and actionable."""
        resp = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": prompt}
            ],
            max_tokens=400,
            temperature=0.7,
        )
        return resp.choices[0].message.content.strip()
    except Exception as e:
        return f"(OpenAI error) {e}"


def process_nl(text: str) -> dict:
    text_l = text.lower()
    # rule-based commands
    if any(k in text_l for k in ("generate", "diagram", "draw", "create diagram")):
        # trigger generation and return URL
        generate_diagram(png=True)
        return {"action": "generate", "svg": "/diagram.svg", "png": "/diagram.png", "message": "Generated diagram."}

    if any(k in text_l for k in ("list services", "services", "list service", "what services")):
        resources = load_resources()
        # collect service-like entries
        services = [r.get("name") for r in resources if r.get("abstract") is True or "Service" in (r.get("subtitle") or "") or "Service" in (r.get("name") or "")]
        services = services[:50]
        return {"action": "list_services", "services": services}

    if any(k in text_l for k in ("count", "how many", "total")):
        resources = load_resources()
        return {"action": "count", "total": len(resources)}

    # fallback to OpenAI if available
    if OPENAI_AVAILABLE and os.environ.get("OPENAI_API_KEY"):
        out = call_openai(text)
        return {"action": "llm", "response": out}

    # default fallback
    return {"action": "unknown", "message": "I couldn't understand the request. Try 'generate diagram', 'list services', or 'how many resources'."}


@app.get('/', response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.post('/api/nl')
async def api_nl(request: Request):
    data = await request.json()
    text = data.get('text', '')
    result = process_nl(text)
    return JSONResponse(result)


@app.get('/api/resources')
async def api_resources():
    return JSONResponse(load_resources())


@app.post('/api/generate')
async def api_generate(png: bool = Form(False), background: BackgroundTasks = None):
    # Run in background to return quickly
    if background is not None:
        background.add_task(generate_diagram, png)
        return JSONResponse({"status": "started"})
    else:
        generate_diagram(png)
        return JSONResponse({"status": "done", "svg": "/diagram.svg", "png": "/diagram.png"})


@app.post('/api/resources')
async def api_create_resource(request: Request):
    """Create a new resource (POST body as JSON)."""
    data = await request.json()
    resources = load_resources()
    new_res = {"name": data.get("name"), "subtitle": data.get("subtitle"), "color": data.get("color", "#CCCCCC")}
    resources.append(new_res)
    _save_resources(resources)
    return JSONResponse({"status": "created", "resource": new_res})


@app.put('/api/resources/{name}')
async def api_update_resource(name: str, request: Request):
    """Update an existing resource."""
    data = await request.json()
    resources = load_resources()
    for r in resources:
        if r.get("name") == name:
            r.update({k: data[k] for k in ["subtitle", "color", "icon"] if k in data})
            _save_resources(resources)
            return JSONResponse({"status": "updated", "resource": r})
    return JSONResponse({"error": "not found"}, status_code=404)


@app.delete('/api/resources/{name}')
async def api_delete_resource(name: str):
    """Delete a resource by name."""
    resources = load_resources()
    resources = [r for r in resources if r.get("name") != name]
    _save_resources(resources)
    return JSONResponse({"status": "deleted"})


def _save_resources(resources):
    """Write resources back to aws.ilograph (YAML)."""
    import yaml
    doc = {"resources": resources}
@app.get('/editor', response_class=HTMLResponse)
async def editor(request: Request):
    return templates.TemplateResponse("editor.html", {"request": request})


@app.get('/api/diagrams')
async def api_list_diagrams():
    return JSONResponse({"diagrams": list_diagrams()})


@app.post('/api/diagrams/{name}')
async def api_save_diagram(name: str, request: Request):
    data = await request.json()
    result = save_diagram(name, data)
    return JSONResponse(result)


@app.get('/api/diagrams/{name}')
async def api_load_diagram(name: str):
    data = load_diagram(name)
    return JSONResponse(data)


@app.delete('/api/diagrams/{name}')
async def api_delete_diagram(name: str):
    result = delete_diagram(name)
    return JSONResponse(result)


@app.get('/api/diagrams/{name}/svg')
async def api_diagram_svg(name: str):
    data = load_diagram(name)
    if not data:
        return JSONResponse({"error": "not found"}, status_code=404)
    svg = export_diagram_svg(data)
    return HTMLResponse(svg)


@app.get('/diagram.svg')dump(doc, default_flow_style=False, sort_keys=False))


@app.get('/diagram.svg')
async def get_svg():
    if DIAGRAM_SVG.exists():
        return FileResponse(DIAGRAM_SVG)
    return JSONResponse({"error": "diagram.svg not found"}, status_code=404)


@app.get('/diagram.png')
async def get_png():
    if DIAGRAM_PNG.exists():
        return FileResponse(DIAGRAM_PNG)
    return JSONResponse({"error": "diagram.png not found"}, status_code=404)
