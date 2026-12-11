SHELL := /bin/bash
PY ?= python3
DBT ?= dbt
PROFILES_DIR ?= .

.DEFAULT_GOAL := help
.PHONY: help install provision generate load staging snapshot build test queries previews clean

help:
	@echo "Targets:"
	@echo "  install     install Python dependencies"
	@echo "  provision   create warehouse, schemas, stages and RAW tables"
	@echo "  generate    build the synthetic CSV extracts into data/raw"
	@echo "  load        upload the extracts and COPY INTO RAW"
	@echo "  staging     build the dbt staging views"
	@echo "  snapshot    run the SCD2 snapshot"
	@echo "  build       dbt build (models and tests)"
	@echo "  test        run the pytest suite"
	@echo "  queries     run the 16 business queries"
	@echo "  previews    render the Power BI dashboard previews"
	@echo "  clean       remove local build artefacts"

install:
	$(PY) -m pip install -r requirements.txt

provision:
	$(PY) -m python.utils.run_sql \
		snowflake/01_environment_setup/*.sql \
		snowflake/02_database_schemas/*.sql \
		snowflake/04_file_formats_stages/*.sql \
		snowflake/05_data_loading/01_load_audit.sql \
		snowflake/03_raw_tables/01_create_raw_tables.sql \
		snowflake/11_security_rbac/01_roles_grants.sql

generate:
	$(PY) -m python.generators.run_all

load:
	$(PY) -m python.ingestion.loader

staging:
	$(DBT) run --select staging --profiles-dir $(PROFILES_DIR)

snapshot:
	$(DBT) snapshot --profiles-dir $(PROFILES_DIR)

build: staging snapshot
	$(DBT) build --profiles-dir $(PROFILES_DIR)

test:
	$(PY) -m pytest tests -q

queries:
	$(PY) -m python.validation.business_queries

previews:
	$(PY) -m python.validation.dashboard_previews

clean:
	rm -rf target logs .pytest_cache
	find . -name '__pycache__' -type d -prune -exec rm -rf {} +
