PYTHON ?= python
STREAMLIT ?= streamlit
PYTEST ?= pytest
RUFF ?= ruff

.PHONY: scrape prepare train evaluate app test lint format all

scrape:
	$(PYTHON) scripts/01_scrape.py

prepare:
	$(PYTHON) scripts/03_prepare.py

train:
	$(PYTHON) scripts/04_train.py

evaluate:
	$(PYTHON) scripts/05_evaluate.py

app:
	$(STREAMLIT) run app/streamlit_app.py

test:
	$(PYTEST)

lint:
	$(RUFF) check .

format:
	$(RUFF) format .

all:
	$(PYTHON) scripts/run_all.py --stage all
