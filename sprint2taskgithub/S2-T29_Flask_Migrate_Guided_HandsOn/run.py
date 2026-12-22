from app import create_app
from app import models  # Ensure models are imported for Alembic metadata discovery

app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
