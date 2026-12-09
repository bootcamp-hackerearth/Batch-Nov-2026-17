# W2D5 – OOP Pillars, Modules & Virtual Environments (S1-T28)

## 1. Four OOP pillars
- **Encapsulation:** keep related state and operations together and expose controlled methods.
- **Abstraction:** show the required interface while hiding implementation detail.
- **Inheritance:** create a specialised class from a base class when an actual “is-a” relationship exists.
- **Polymorphism:** use a common interface with different implementations.

Prefer composition when one object simply uses another; inheritance should not be forced.

## 2. Modules and packages
A module is a `.py` file. A package is a directory of modules, commonly containing `__init__.py`. Imports let the application separate ingestion, features, detection and work orders.

## 3. Virtual environments
A virtual environment isolates dependencies for one project:
```bash
python -m venv .venv
python -m pip install -r requirements.txt
python -m pip freeze
```
Keep `.venv/` out of Git. `requirements.txt` records the packages needed to run the project.

## 4. MFG-CP-05 use
The project package separates `ingest`, `features`, `detection`, `budget`, `workorders` and `models_eval`. This keeps each module focused and makes unit testing easier.

## 5. Quick revision
Use encapsulation to protect state, abstraction for simple interfaces, inheritance for true specialisation, polymorphism for interchangeable behaviour, and packages to organise code.
