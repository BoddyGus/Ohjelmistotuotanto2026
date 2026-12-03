CREATE TABLE bibliographic_references (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  citation_key TEXT NOT NULL UNIQUE,
  type TEXT NOT NULL,
  author TEXT NOT NULL,
  title TEXT NOT NULL,
  year INTEGER NOT NULL,
  publication TEXT
);

CREATE TABLE tags (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL UNIQUE
);

CREATE TABLE reference_tags(
  reference_id INTEGER NOT NULL,
  tag_id INTEGER NOT NULL,
  PRIMARY KEY (reference_id, tag_id),
  FOREIGN KEY (reference_id) REFERENCES bibliographic_references(id),
  FOREIGN KEY (tag_id) REFERENCES tags(id)
);