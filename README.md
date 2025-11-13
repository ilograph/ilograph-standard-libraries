# ilograph-standard-libraries
Standard libraries for use with Ilograph Interactive Diagrams (https://app.ilograph.com)

Libraries should use icons listed here: https://www.ilograph.com/docs/iconlist.txt

Needed: Azure, GCP and "general" libraries

## Build / generate diagrams locally

### Prereqs
- Python 3.8+
- pip

### Install dependencies
```bash
python3 -m pip install --user -r requirements.txt
```

### Generate diagrams (CLI)

Single SVG and PNG:
```bash
python3 generate_diagram.py --png
```

Per-service PNGs and combined PDF:
```bash
python3 generate_all.py
```

### Interactive web app

Start the web server:
```bash
python3 -m uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

Or use `make serve`:
```bash
make serve
```

Then open http://localhost:8000 in your browser. Features:
- **Natural language queries** — ask "generate diagram", "list services", "how many resources", etc.
- **OpenAI integration** — set `OPENAI_API_KEY` env var for LLM-powered requests.
- **Resource management** — view, create, edit, and delete resources from the UI.
- **Diagram generation** — trigger SVG/PNG generation from the UI.
- **Real-time edits** — changes are saved back to `aws.ilograph` immediately.

### Lint

Check YAML syntax:
```bash
yamllint aws.ilograph
```

### Makefile targets

```bash
make install      # Install dependencies
make diagrams     # Generate single SVG+PNG
make all-diagrams # Generate per-service PNGs + PDF
make lint         # Run yamllint
make serve        # Start the web app
make clean        # Remove generated files
```

## CI

A GitHub Actions workflow at `.github/workflows/ci.yml` runs on every push:
- Installs dependencies
- Runs `yamllint` on `aws.ilograph`
- Generates `diagram.svg` and `diagram.png`
- Uploads diagrams as workflow artifacts

## OpenAI Integration

To use OpenAI for natural language understanding, set the `OPENAI_API_KEY` environment variable:

```bash
export OPENAI_API_KEY="sk-..."
python3 -m uvicorn app:app --host 0.0.0.0 --port 8000
```

The app will use `gpt-3.5-turbo` for complex queries. Built-in rule-based parsing handles common requests like "generate diagram" and "list services" without needing OpenAI.

## API Endpoints

- `GET /` — interactive web UI
- `POST /api/nl` — send natural-language request (body: `{"text": "..."}`)
- `GET /api/resources` — list all resources
- `POST /api/resources` — create a new resource (body: `{"name": "...", "subtitle": "...", "color": "..."}`)
- `PUT /api/resources/{name}` — update a resource
- `DELETE /api/resources/{name}` — delete a resource
- `POST /api/generate` — trigger diagram generation (form: `png=true` optional)
- `GET /diagram.svg` — serve generated SVG
- `GET /diagram.png` — serve generated PNG