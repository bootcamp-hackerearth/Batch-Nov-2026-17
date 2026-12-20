# MFG-CP-05 Project Structure

The core application layout follows Technical Design Document v1.1, Section 20.
Bootstrap/Jinja templates are intentionally excluded as requested. The existing
CLI, Flask API, migrations, Postman collections, and compatibility import paths
are retained so the integrated Sprint 1/Sprint 2 project continues to work.

```text
MFG-CP-05/
├── app/
│   ├── __init__.py
│   ├── models.py
│   ├── data.py
│   ├── rules.py
│   ├── alerts.py
│   ├── health.py
│   ├── report.py
│   ├── routes.py
│   ├── extensions.py
│   ├── config.py
│   ├── api/                 # compatibility import for existing route path
│   ├── services/            # compatibility imports for existing service paths
│   └── cli/                 # Sprint 1 CLI
├── sql/
│   └── dataset.sql
├── database/                # original schema/import scripts retained
├── tests/
├── migrations/
├── postman/
├── docs/
├── README.md
├── requirements.txt
├── run_api.py
└── run_cli.py
```

`app/data.py` is the canonical database reading layer. It excludes invalid
readings from analysis while returning their count; invalid source rows remain
stored in MySQL.
