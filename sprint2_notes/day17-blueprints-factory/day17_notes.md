# Day 17 Notes – Blueprints & the App Factory
W4D2 | 08-12-2026 | Pod plan MC-17 | Branch: `day17-blueprints-factory / feature/app-factory`

## What it is
The app factory pattern builds the Flask app inside a `create_app()` function. A blueprint groups related routes (and their URL prefix) into a module that is registered on the app.

## Why it is used
MFG-CP-05 has several areas (readings, assets, alerts, failures, models). Blueprints keep each area in its own module, and the factory allows different configs for development, testing and production.

## Key terms
- `create_app()`
- `Blueprint`, `register_blueprint`, `url_prefix`
- Config classes (`DevConfig`, `ProdConfig`)
- Environment variables
- Circular imports

## Explain it in 5 points
1. `create_app()` creates the app on demand, which makes testing easy.
2. Each blueprint owns one feature area and a URL prefix such as `/api/v1/alerts`.
3. Config classes read values from environment variables.
4. Import blueprints inside `create_app` to avoid circular imports.
5. The folder structure should match the repository convention.

## Where it is used in MFG-CP-05
Separate blueprints for `readings`, `assets`, `alerts`, `failures` and `models`, all registered under `/api/v1`.

## Today's project task (MFG-CP-05)
Create MySQL tables `reading` and `window_feature` with their SQLAlchemy models.

## Doubts to clear with pod or trainer
- Where should the `db` object live so models can import it safely?
- How do tests create an app with a test config?

## My own notes
(Write in your own words after the discussion.)
