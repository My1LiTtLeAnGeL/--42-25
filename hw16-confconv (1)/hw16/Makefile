PYTHON ?= python3

.PHONY: install test run clean

install:
	$(PYTHON) -m pip install -r requirements.txt

test:
	$(PYTHON) -m pytest -v

run:
	./run.sh -i examples/web_server.conf -o out.toml
	cat out.toml

clean:
	rm -rf .pytest_cache out.toml
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
