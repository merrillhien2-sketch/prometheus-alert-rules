.PHONY: validate lint install

validate:
	python scripts/validate_rules.py -v

lint:
	python -m py_compile scripts/validate_rules.py

install:
	cp rules/*.yml /etc/prometheus/rules/

test: validate lint
	@echo "All checks passed"
