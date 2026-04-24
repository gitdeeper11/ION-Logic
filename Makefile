# ION-Logic Makefile

.PHONY: install test clean build docs run

install:
	pip install -e .[dev]

test:
	pytest tests/ -v --cov=ion_logic

clean:
	rm -rf build/ dist/ *.egg-info .pytest_cache .coverage htmlcov

build:
	python -m build

docs:
	cd docs && make html

run:
	python bin/compute_lfi.py --platform test --verbose

benchmark:
	python scripts/benchmark.py --all
