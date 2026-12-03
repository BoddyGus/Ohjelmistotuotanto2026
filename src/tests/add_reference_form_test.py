import re

from app import app
from reference_validation import REQUIRED_REFERENCE_FIELDS


def test_add_reference_form_labels_match_required_fields(monkeypatch):
    monkeypatch.setattr("app.get_tags", lambda: [])
    html = app.test_client().get("/new_reference").get_data(as_text=True)

    assert "Fields marked with * are required." in html
    for field, label in REQUIRED_REFERENCE_FIELDS.items():
        assert (
            f'<label for="{field}">{label}: '
            '<span class="required-indicator" aria-hidden="true">*</span></label>'
        ) in html
        assert re.search(
            rf'<(?:input|select)\b(?=[^>]*\bname="{field}")[^>]*\brequired\b',
            html,
        )

    assert (
        '<label for="publication">Publication: '
        '<span class="optional-indicator">(optional)</span></label>'
    ) in html
    assert not re.search(
        r'<input\b(?=[^>]*\bname="publication")[^>]*\brequired\b',
        html,
    )
