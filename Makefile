.PHONY: test validate kustomize-local kustomize-ci install readme-screenshot

PYTHON ?= python3
PIP ?= $(PYTHON) -m pip

install:
	$(PIP) install -e ".[dev]"

readme-screenshot: install
	$(PYTHON) scripts/generate_readme_terminal_png.py

test: install
	$(PYTHON) -m pytest -q

kustomize-ci:
	kubectl kustomize k8s/overlays/ci

kustomize-local:
	kubectl kustomize k8s/overlays/local

validate:
	@kubectl kustomize k8s/overlays/ci > /tmp/sas-ci.yaml
	@kubectl kustomize k8s/overlays/local > /tmp/sas-local.yaml
	@test -s /tmp/sas-ci.yaml
	@test -s /tmp/sas-local.yaml
	@grep -q '^kind: Namespace$$' /tmp/sas-ci.yaml
	@grep -q 'kind: NetworkPolicy$$' /tmp/sas-local.yaml
