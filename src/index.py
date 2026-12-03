from app import app
from db_helper import ensure_schema

if __name__ == "__main__":
    with app.app_context():
        ensure_schema()
    app.run(port=5001, host="0.0.0.0", debug=True)
