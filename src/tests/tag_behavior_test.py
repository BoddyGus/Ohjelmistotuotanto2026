import pytest
from sqlalchemy import text

from app import app
from config import db
from db_helper import ensure_schema, reset_db, setup_db
from repositories.reference_repository import add_reference, get_references
from repositories.tag_repository import (
    create_tag,
    get_tags,
    get_tags_for_reference,
    set_tags_for_reference,
)

@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.app_context():
        setup_db()
    return app.test_client()


def test_ensure_schema_adds_tag_tables_without_dropping_existing_references():
    with app.app_context():
        setup_db()
        reference_id = add_reference(
            "existing-reference", "book", "Author", "Existing title", 2024, None
        )
        db.session.execute(text("DROP TABLE reference_tags"))
        db.session.execute(text("DROP TABLE tags"))
        db.session.commit()

        ensure_schema()
        ensure_schema()

        reference = get_references()[0]
        assert reference.id == reference_id
        assert reference.title == "Existing title"
        assert get_tags() == []


@pytest.mark.usefixtures("client")
def test_reset_db_clears_reference_tags_before_references():
    with app.app_context():
        tag_id = create_tag("reading")
        reference_id = add_reference(
            "tagged-reference", "book", "Author", "Tagged title", 2024, None
        )
        set_tags_for_reference(reference_id, [tag_id])

        reset_db()

        assert get_references() == []
        assert [tag.name for tag in get_tags()] == ["reading"]


def reference_form(citation_key, tag_ids=None, new_tag=""):
    data = {
        "citation_key": citation_key,
        "type": "book",
        "author": "Test Author",
        "title": "Test Title",
        "year": "2024",
        "publication": "",
        "new_tag": new_tag,
    }
    if tag_ids is not None:
        data["tag_ids"] = [str(tag_id) for tag_id in tag_ids]
    return data

def test_new_reference_form_creates_and_assigns_multiple_new_tags(client):
    with app.app_context():
        existing_tag_id = create_tag("Existing")

    response = client.post(
        "/new_reference",
        data=reference_form(
            "tagged-book",
            tag_ids=[existing_tag_id],
            new_tag=" literature, , Theory, literature, EXISTING ",
        ),
    )

    assert response.status_code == 302

    with app.app_context():
        references = get_references()
        assert len(references) == 1
        assert {tag.name for tag in references[0].tags} == {
            "Existing",
            "literature",
            "Theory",
        }
        assert {tag.name for tag in get_tags()} == {
            "Existing",
            "literature",
            "Theory",
        }


def test_edit_reference_form_creates_and_assigns_multiple_new_tags(client):
    response = client.post(
        "/new_reference",
        data=reference_form("tagged-book"),
    )
    assert response.status_code == 302

    with app.app_context():
        reference_id = get_references()[0].id

    response = client.post(
        f"/references/{reference_id}/edit",
        data=reference_form("tagged-book", new_tag="reading, research"),
    )
    assert response.status_code == 302

    with app.app_context():
        assert {tag.name for tag in get_tags_for_reference(reference_id)} == {
            "reading",
            "research",
        }

def test_editing_reference_can_remove_one_tag(client):
    with app.app_context():
        first_tag_id = create_tag("reading")
        second_tag_id = create_tag("research")

    response = client.post(
        "/new_reference",
        data=reference_form(
            "multi-tag-book",
            tag_ids=[first_tag_id, second_tag_id],
        ),
    )
    assert response.status_code == 302

    with app.app_context():
        reference_id = get_references()[0].id
        initial_tags = get_tags_for_reference(reference_id)
        assert {tag.name for tag in initial_tags} == {"reading", "research"}

    response = client.post(
        f"/references/{reference_id}/edit",
        data=reference_form("multi-tag-book", tag_ids=[second_tag_id]),
    )
    assert response.status_code == 302

    with app.app_context():
        assigned_tags = get_tags_for_reference(reference_id)
        assert [tag.name for tag in assigned_tags] == ["research"]

def test_tag_filter_shows_only_mathing_references_and_displays_tag(client):
    with app.app_context():
        tag_id = create_tag("history")
        matching_id = add_reference(
            "matching-book", "book", "Author", "History Book", 2020, None
        )
        add_reference(
            "other-book", "book", "Author", "Other Book", 2021, None
        )
        set_tags_for_reference(matching_id, [tag_id])

    response = client.get(f"/?tag_id={tag_id}")
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "matching-book" in html
    assert "other-book" not in html
    assert "history" in html

    response = client.get(f"/references/{matching_id}")
    assert response.status_code == 200
    assert "history" in response.get_data(as_text=True)
