# Raqwani Data and ETL

This repository contains Raqwani division source data and the Bronze ingestion package in `etl/`.

Operational source folders are loaded independently. The enterprise data dictionary folder contains reference documentation and is not an ETL source division.

See [etl/README.md](etl/README.md) for setup and commands.

# Ecotech Shutdown
.\.venv\Scripts\python.exe -m raqwani_etl.silver.ecotech_shutdown

# Healthcare and Medical Supplies
.\.venv\Scripts\python.exe -m raqwani_etl.silver.healthcare_medical_supplies

# Industrial Trading
.\.venv\Scripts\python.exe -m raqwani_etl.silver.industrial_trading

# Piping and Fabrication
.\.venv\Scripts\python.exe -m raqwani_etl.silver.piping_fabrication


.\.venv\Scripts\python.exe .\scripts\apply_silver_ddl.py --metro-only
.\.venv\Scripts\python.exe -m raqwani_etl.silver.metro
.\.venv\Scripts\python.exe -m raqwani_etl.silver.metro --incremental

# After an incremental run fails, resume it with:
.\.venv\Scripts\python.exe -m raqwani_etl.silver.metro --resume