# ilograph-standard-libraries
Standard libraries for use with Ilograph Interactive Diagrams (https://app.ilograph.com)

Libraries should use icons listed here: https://www.ilograph.com/docs/iconlist.txt

Needed: Azure, GCP and "general" libraries

How to build / generate diagrams locally

Prereqs:
- Python 3.8+
- pip

Install dependencies:

```bash
python3 -m pip install --user -r requirements.txt
```

Generate a single SVG and PNG:

```bash
python3 generate_diagram.py --png
```

Generate per-service PNGs and a combined PDF:

```bash
python3 generate_all.py
```

Lint the `aws.ilograph` YAML:

```bash
yamllint aws.ilograph
```

CI

A GitHub Actions workflow is included at `.github/workflows/ci.yml` which installs dependencies, runs `yamllint`, and generates `diagram.svg` and `diagram.png` as artifacts.