from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

# Use this only if the existing project does not already define db.
db = SQLAlchemy()
migrate = Migrate()
