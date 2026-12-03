from config import db, app
from sqlalchemy import text
import os

def reset_db():
    print("Clearing contents from table bibliographic_references")
    db.session.execute(text("DELETE FROM bibliographic_references"))
    db.session.commit()

def tables():
  """Returns all table names from the database"""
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
  if len(tables_in_db) > 0:
    print(f"Tables exist, dropping: {', '.join(tables_in_db)}")
    for table in reversed(tables_in_db):
      sql = text(f"DROP TABLE {table}")
      db.session.execute(sql)
    db.session.commit()

  print("Creating database")

  # Read schema from schema.sql file
  schema_path = os.path.join(os.path.dirname(__file__), 'schema.sql')
  with open(schema_path, 'r') as f:
    schema_sql = f.read().strip()

  # SQLite executes one SQL statement at a time,
  # so execute each schema statement separately.
  for statement in schema_sql.split(";"):
    statement = statement.strip()
    if statement:
      db.session.execute(text(statement))

  # Save all table creations.
  db.session.commit()
if __name__ == "__main__":
    with app.app_context():
      setup_db()
