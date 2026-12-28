.PHONY: validate test-rules lint install

validate:
	python scripts/validate_rules.py -v

lint:
	python -m py_compile scripts/validate_rules.py

install:
	cp rules/*.yml /etc/prometheus/rules/

test-rules:
	promtool test rules tests/*.test.yml

test: validate test-rules lint
	@echo "All checks passed"
