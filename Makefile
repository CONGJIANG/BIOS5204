PYTHON := $(if $(wildcard .venv/bin/python),.venv/bin/python,python3)
.PHONY: all watch documents preview setup
all:
	$(PYTHON) scripts/build_all.py
watch:
	$(PYTHON) scripts/watch_syllabus.py
documents:
	$(PYTHON) scripts/build_all.py --documents-only
preview:
	quarto preview --no-watch-inputs
setup:
	python3 -m venv .venv
	.venv/bin/python -m pip install -r requirements.txt
