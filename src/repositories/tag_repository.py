from sqlalchemy import text

from config import db
from entities.tag import Tag

def create_tag(name):
    result = db.session.execute(
        text("INSERT INTO tags (name) VALUES (:name)"),
        {"name": name},
    )
    db.session.commit()
    return result.lastrowid

def get_tags():
    result = db.session.execute(
        text("SELECT id, name FROM tags ORDER BY name")
    )
    return [Tag(row[0], row[1]) for row in result.fetchall()]

def assign_tags_to_reference(reference_id, tag_ids):
    assignments = [
        {"reference_id": reference_id, "tag_id": tag_id}
        for tag_id in tag_ids
    ]
    if not assignments:
        return

    db.session.execute(
        text("""
            INSERT INTO reference_tags (reference_id, tag_id)
            VALUES (:reference_id, :tag_id)
            """),
        assignments,
    )
    db.session.commit()

def remove_tag_from_reference(reference_id, tag_id):
    result = db.session.execute(
        text("""
            DELETE FROM reference_tags
            WHERE reference_id = :reference_id AND tag_id = :tag_id
            """),
            {"reference_id": reference_id, "tag_id": tag_id},
    )
    db.session.commit()
    return result.rowcount > 0

def get_tags_for_reference(reference_id):
    result = db.session.execute(
        text("""
            SELECT tags.id, tags.name
            FROM tags
            JOIN reference_tags ON reference_tags.tag_id = tags.id
            WHERE reference_tags.reference_id = :reference_id
            ORDER BY tags.name
            """),
            {"reference_id": reference_id},
    )
    return [Tag(row[0], row[1]) for row in result.fetchall()]

def set_tags_for_reference(reference_id, tag_ids):
    db.session.execute(
        text("""
            DELETE FROM reference_tags
            WHERE reference_id = :reference_id
        """),
        {"reference_id": reference_id},
    )
    assingments = [
        {"reference_id": reference_id, "tag_id": tag_id}
        for tag_id in dict.fromkeys(tag_ids)
    ]
    if assingments:
        db.session.execute(
            text("""
            INSERT INTO reference_tags (reference_id, tag_id)
            VALUES (:reference_id, :tag_id)
            """),
            assingments,
        )
    db.session.commit()