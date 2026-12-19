# Day 25 Notes – Flask-Migrate & Sprint 2 Project Completion
W5D5 | 18-12-2026 | Pod plan MC-25 | Branch: `day25-migrations-sprint2 / feature/sprint2-complete`

## What it is
Flask-Migrate (Alembic) records changes to the database schema as versioned migration scripts: `flask db init`, `migrate`, `upgrade`. Environment variables in a `.env` file keep secrets out of the code.

## Why it is used
Migrations let anyone rebuild the MFG-CP-05 database from empty and keep every environment in step. The README and Postman collection let reviewers run and test the API.

## Key terms
- `flask db init/migrate/upgrade/downgrade`
- Migration script
- `.env` and `.env.example`
- python-dotenv
- API README
- Postman collection export

## Explain it in 5 points
1. Migrations are version control for the schema.
2. Review each generated migration before upgrading.
3. Never commit real secrets; commit `.env.example`.
4. The README explains setup, run, endpoints and tests.
5. The demo and viva need a clear story of the code path.

## Where it is used in MFG-CP-05
Run `flask db upgrade` on an empty database and get all tables.

## Today's project task (MFG-CP-05)
Add Flask-Migrate migrations for all tables; move the database URL and secret key to `.env`; export the Postman collection; write the API README. Checkpoint: all 8 endpoints in TDD section 14 respond as documented; migrations run from empty. Milestone: External Review #2 (Viva + Project).

## Doubts to clear with pod or trainer
- How to handle a migration that fails halfway?
- What will the reviewers ask in the viva?

## My own notes
(Write in your own words after the discussion.)
