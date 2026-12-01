from config import db
from sqlalchemy import text
from entities.reference import Reference
from repositories.tag_repository import get_tags_for_reference


def get_references():
    result = db.session.execute(text("""
        SELECT id, citation_key, type, author, title, year, publication
        FROM bibliographic_references
    """))

    references = [
        Reference(row[0], row[1], row[2], row[3], row[4], row[5], row[6])
        for row in result.fetchall()
    ]
    for reference in references:
        reference.tags = get_tags_for_reference(reference.id)

    return references


def filter_references(references, author=None, year=None, publication=None, tag_id=None):
    """Return references that match all given filters. Empty filters are ignored."""
    author = (author or "").strip().lower()
    publication = (publication or "").strip().lower()
    year = str(year).strip() if year else ""

    result = []
    for ref in references:
        if author and author not in ref.author.lower():
            continue
        if year and str(ref.year) != year:
            continue
        if publication and publication not in (ref.publication or "").lower():
            continue
        if tag_id is not None and not any(tag.id == tag_id for tag in ref.tags):
            continue
        result.append(ref)
    return result


def add_reference(citation_key, reference_type, author, title, year, publication):
    result = db.session.execute(
        text("""
            INSERT INTO bibliographic_references
                (citation_key, type, author, title, year, publication)
            VALUES
                (:citation_key, :type, :author, :title, :year, :publication)
        """),
        {
            "citation_key": citation_key,
            "type": reference_type,
            "author": author,
            "title": title,
            "year": year,
            "publication": publication,
        },
    )
    db.session.commit()
    return result.lastrowid

def get_reference(reference_id):
    result = db.session.execute(
        text("""
            SELECT id, citation_key, type, author, title, year, publication
            FROM bibliographic_references
            WHERE id = :id
        """),
        {"id": reference_id},
    )
    row = result.fetchone()

    if row is None:
        return None

    reference = Reference(row[0], row[1], row[2], row[3], row[4], row[5], row[6])
    reference.tags = get_tags_for_reference(reference_id)
    return reference

def delete_reference(reference_id):
    params = {"id": reference_id}

    db.session.execute(
        text("""
            DELETE FROM reference_tags
            WHERE reference_id = :id
        """),
        params,
    )

    result = db.session.execute(
        text("""
            DELETE FROM bibliographic_references
            WHERE id = :id
        """),
        {"id": reference_id},
    )
    db.session.commit()
    return result.rowcount > 0


def update_reference(
    reference_id, citation_key, reference_type, author, title, year, publication
):
    db.session.execute(
        text("""
            UPDATE bibliographic_references
            SET citation_key = :citation_key,
                type = :type,
                author = :author,
                title = :title,
                year = :year,
                publication = :publication
            WHERE id = :id
        """),
        {
            "id": reference_id,
            "citation_key": citation_key,
            "type": reference_type,
            "author": author,
            "title": title,
            "year": year,
            "publication": publication,
        },
    )
    db.session.commit()