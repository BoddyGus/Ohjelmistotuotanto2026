import os

from sqlalchemy import text

from config import app, db


def reset_db():
    print("Clearing contents from table bibliographic_references")
    db.session.execute(text("DELETE FROM reference_tags"))
    db.session.execute(text("DELETE FROM bibliographic_references"))
    db.session.commit()


def tables():
    """Returns all table names from the database."""
    sql = text(
        "SELECT name FROM sqlite_master "
        "WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
    )

    result = db.session.execute(sql)
    return [row[0] for row in result.fetchall()]


def setup_db():
    """
    Creating the database
    If database tables already exist, those are dropped before the creation
    """
    tables_in_db = tables()
    if tables_in_db:
        print(f"Tables exist, dropping: {', '.join(tables_in_db)}")
        for table in reversed(tables_in_db):
            db.session.execute(text(f"DROP TABLE {table}"))
        db.session.commit()

    print("Creating database")

    schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
    with open(schema_path, "r", encoding="utf-8") as schema_file:
        schema_sql = schema_file.read().strip()

    for statement in schema_sql.split(";"):
        statement = statement.strip()
        if statement:
            db.session.execute(text(statement))

    db.session.commit()


def ensure_schema():
    """Create missing tables without dropping or modifying existing data."""
    schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
    with open(schema_path, "r", encoding="utf-8") as schema_file:
        schema_sql = schema_file.read().strip()

    for statement in schema_sql.split(";"):
        statement = statement.strip()
        if statement.startswith("CREATE TABLE "):
            statement = statement.replace(
                "CREATE TABLE ",
                "CREATE TABLE IF NOT EXISTS ",
                1,
            )
        if statement:
            db.session.execute(text(statement))

    db.session.commit()


if __name__ == "__main__":
    with app.app_context():
        setup_db()
