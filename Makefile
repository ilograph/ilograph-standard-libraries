PY=python3
PIP=$(PY) -m pip

.PHONY: install build diagrams lint clean

install:
	$(PIP) install --user -r requirements.txt

diagrams:
	$(PY) generate_diagram.py --png

all-diagrams:
	$(PY) generate_all.py

lint:
	yamllint aws.ilograph

clean:
	rm -rf diagram.svg diagram.png diagrams

serve:
	$(PY) -m uvicorn app:app --reload --host 0.0.0.0 --port 8000
