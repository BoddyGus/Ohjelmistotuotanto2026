
from flask import render_template, jsonify, request, flash, redirect, url_for, Response, abort
from sqlalchemy.exc import IntegrityError
from werkzeug.exceptions import BadRequest

from db_helper import reset_db
from repositories import reference_repository
from repositories.bibtex_formatter import (
    format_article_reference,
    format_book_reference,
    format_inproceeding_reference,
)
from repositories.tag_repository import (
    create_tag,
    get_tags,
    get_tags_for_reference,
    set_tags_for_reference,
)
from reference_validation import (
    ReferenceValidationError,
    is_duplicate_citation_key,
    validate_reference,
)
from reference_types import get_reference_type
from services.doi_lookup import DoiLookupError, lookup_doi
from services.publication_url import (
    retrieve_publication_metadata,
    UnsupportedPublicationUrl,
    PublicationMetadataNotFound,
    PublicationFetchError,
)

from config import app, db, test_env

get_references = reference_repository.get_references
filter_references = reference_repository.filter_references
add_reference = reference_repository.add_reference
get_reference = reference_repository.get_reference
delete_reference = reference_repository.delete_reference
update_reference = reference_repository.update_reference

def submitted_tag_ids():
    try:
        tag_ids = [
            int(value) for value in request.form.getlist("tag_ids")
        ]
    except ValueError:
        return None

    existing_ids = {tag.id for tag in get_tags()}
    if not set(tag_ids).issubset(existing_ids):
        return None

    return list(dict.fromkeys(tag_ids))

def add_new_tags(tag_names, selected_tag_ids):
    tags_by_name = {
        tag.name.casefold(): tag.id
        for tag in get_tags()
    }

    for name in tag_names.split(","):
        name = name.strip()
        if not name:
            continue

        normalized_name = name.casefold()
        tag_id = tags_by_name.get(normalized_name)
        if tag_id is None:
            tag_id = create_tag(name)
            tags_by_name[normalized_name] = tag_id
        selected_tag_ids.append(tag_id)

    return list(dict.fromkeys(selected_tag_ids))

def format_references_as_bibtex(references):
    formatters = {
        "inproceedings": format_inproceeding_reference,
        "article": format_article_reference,
        "book": format_book_reference,
    }

    entries = []
    for reference in references:
        formatter = formatters.get(reference.type)
        if formatter is None:
            abort(500, description=f"Unsupported reference type: {reference.type}")
        entries.append(formatter(reference))

    return "\n\n".join(entries)

def selected_references(reference_ids):
    if not isinstance(reference_ids, list):
        abort(400, description="Reference IDs must be provided as a list.")

    parsed_ids = []
    for reference_id in reference_ids:
        if isinstance(reference_id, bool):
            abort(400, description="Reference IDs must be positive integers.")
        try:
            parsed_id = int(reference_id)
        except (TypeError, ValueError):
            abort(400, description="Reference IDs must be positive integers.")
        if parsed_id <= 0 or str(parsed_id) != str(reference_id):
            abort(400, description="Reference IDs must be positive integers.")
        parsed_ids.append(parsed_id)

    references_by_id = {reference.id: reference for reference in get_references()}
    if any(reference_id not in references_by_id for reference_id in parsed_ids):
        abort(400, description="One or more selected references no longer exist.")

    return [
        references_by_id[reference_id]
        for reference_id in dict.fromkeys(parsed_ids)
    ]

@app.route("/")
def index():
    filters = {
        "author": request.args.get("author", "").strip(),
        "year": request.args.get("year", "").strip(),
        "publication": request.args.get("publication", "").strip(),
        "tag_id": request.args.get("tag_id", type=int),
        "search": request.args.get("search", "").strip(),
    }
    all_references = get_references()
    references = filter_references(all_references, **filters)
    filters_active = any(filters.values())

    return render_template(
        "index.html",
        references=references,
        bibtex_preview=format_references_as_bibtex(references),
        filters=filters,
        filters_active=filters_active,
        tags=get_tags(),
    )

@app.route("/fetch_reference_metadata", methods=["POST"])
def fetch_reference_metadata_route():
    """
    Retrieve bibliographic information from a publication URL.

    This route does not save a reference.
    """

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "message": "A valid JSON request is required.",
        }), 400

    publication_url = data.get("url", "")

    if not isinstance(publication_url, str) or not publication_url.strip():
        return jsonify({
            "success": False,
            "message": "Please enter a publication URL.",
        }), 400

    try:
        metadata = retrieve_publication_metadata(publication_url)

        return jsonify({
            "success": True,
            "metadata": metadata,
        }), 200

    except UnsupportedPublicationUrl as error:
        return jsonify({
            "success": False,
            "message": str(error),
        }), 400

    except PublicationMetadataNotFound as error:
        return jsonify({
            "success": False,
            "message": str(error),
        }), 422

    except PublicationFetchError as error:
        return jsonify({
            "success": False,
            "message": str(error),
        }), 502

@app.route("/new_reference", methods=["GET", "POST"])
def new_reference():
    if request.method == "GET":
        return render_template(
            "add_reference.html",
            form_data={},
            editing=False,
            tags=get_tags(),
            selected_tag_ids=[],
        )

    form_data = request.form
    selected_tag_ids = submitted_tag_ids()

    if selected_tag_ids is None:
        flash("Invalid tag selection")
        return render_template(
            "add_reference.html",
            form_data=form_data,
            editing=False,
            tags=get_tags(),
            selected_tag_ids=[],
        ), 400

    try:
        reference_data = validate_reference(form_data)
    except ReferenceValidationError as error:
        flash(str(error))
        return render_template(
            "add_reference.html",
            form_data=form_data,
            editing=False,
            tags=get_tags(),
            selected_tag_ids=selected_tag_ids,
        ), 400

    if get_reference_type(reference_data["reference_type"]) is None:
        flash("Unsupported reference type. Choose book, article, or inproceedings.")
        return render_template(
            "add_reference.html",
            form_data=form_data,
            editing=False,
            tags=get_tags(),
            selected_tag_ids=selected_tag_ids,
            ), 400

    try:
        selected_tag_ids = add_new_tags(
            form_data.get("new_tag", ""),
            selected_tag_ids,
        )

        reference_id = add_reference(**reference_data)
        set_tags_for_reference(reference_id, selected_tag_ids)
    except IntegrityError as error:
        db.session.rollback()
        if is_duplicate_citation_key(error):
            flash("The citation key is already in use.")
        else:
            flash(
                "Could not add reference because one or more values are invalid."
                "Check the citation key and reference details.")
        return render_template(
            "add_reference.html",
            form_data=form_data,
            editing=False,
            tags=get_tags(),
            selected_tag_ids=selected_tag_ids,
        ), 400

    flash("Reference added successfully.", "success")
    return redirect(url_for("index"))


@app.route("/lookup_doi", methods=["POST"])
def lookup_doi_view():
    doi = request.form.get("doi", "").strip()
    try:
        form_data = lookup_doi(doi)
    except DoiLookupError as error:
        flash(str(error))
        return render_template(
            "add_reference.html",
            form_data={"doi": doi},
            editing=False,
            tags=get_tags(),
            selected_tag_ids=[],
        ), 400

    flash("DOI metadata retrieved. Review the fields before adding the reference.", "success")
    return render_template(
        "add_reference.html",
        form_data=form_data,
        editing=False,
        tags=get_tags(),
        selected_tag_ids=[],
    )


@app.route("/references/<int:reference_id>")
def reference_details(reference_id):
    reference = get_reference(reference_id)

    if reference is None:
        return render_template("reference_not_found.html"), 404

    return render_template("reference_details.html", reference=reference)


@app.route("/references/<int:reference_id>/delete", methods=["GET", "POST"])
def delete_reference_view(reference_id):
    reference = get_reference(reference_id)

    if reference is None:
        return render_template("reference_not_found.html"), 404

    if request.method == "GET":
        return render_template("confirm_delete.html", reference=reference)

    delete_reference(reference_id)
    flash("Reference deleted successfully.", "success")
    return redirect(url_for("index"))


@app.route("/references/<int:reference_id>/edit", methods=["GET", "POST"])
# pylint: disable=too-many-return-statements
def edit_reference(reference_id):
    reference = get_reference(reference_id)

    if reference is None:
        return render_template("reference_not_found.html"), 404

    if request.method == "GET":
        form_data = {
            "citation_key": reference.citation_key,
            "type": reference.type,
            "author": reference.author,
            "title": reference.title,
            "year": reference.year,
            "publication": reference.publication or "",
        }
        selected_tag_ids = [
            tag.id for tag in get_tags_for_reference(reference_id)
        ]
        return render_template(
            "add_reference.html",
            form_data=form_data,
            editing=True,
            reference_id=reference_id,
            tags=get_tags(),
            selected_tag_ids=selected_tag_ids,
        )

    form_data = request.form
    selected_tag_ids = submitted_tag_ids()

    if selected_tag_ids is None:
        flash("Invalid tag selection.")
        return render_template(
            "add_reference.html",
            form_data=form_data,
            editing=True,
            reference_id=reference_id,
            tags=get_tags(),
            selected_tag_ids=[],
        ), 400

    try:
        reference_data = validate_reference(form_data)
    except ReferenceValidationError as error:
        flash(str(error))
        return render_template(
            "add_reference.html",
            form_data=form_data,
            editing=True,
            reference_id=reference_id,
            tags=get_tags(),
            selected_tag_ids=selected_tag_ids,
        ), 400

    if get_reference_type(reference_data["reference_type"]) is None:
        flash("Unsupported reference type. Choose book, article, or inproceedings.")
        return render_template(
            "add_reference.html",
            form_data=form_data,
            editing=True,
            reference_id=reference_id,
            tags=get_tags(),
            selected_tag_ids=selected_tag_ids,
        ), 400

    try:
        selected_tag_ids = add_new_tags(
            form_data.get("new_tag", ""),
            selected_tag_ids,
        )

        update_reference(reference_id, **reference_data)
        set_tags_for_reference(reference_id, selected_tag_ids)
    except IntegrityError as error:
        db.session.rollback()
        if is_duplicate_citation_key(error):
            flash("The citation key is already in use.")
        else:
            flash(
                "Could not update reference because one or more values are invalid."
                "Check the citation key and reference details.")
        return render_template(
            "add_reference.html",
            form_data=form_data,
            editing=True,
            reference_id=reference_id,
            tags=get_tags(),
            selected_tag_ids=selected_tag_ids,
        ), 400

    flash("Reference updated successfully.", "success")
    return redirect(url_for("reference_details", reference_id=reference_id))


if test_env:
    @app.route("/reset_db")
    def reset_database():
        reset_db()
        return jsonify({'message': "db reset"})


@app.route("/preview/bibtex", methods=["POST"])
def preview_bibtex():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "A valid JSON request is required."}), 400

    try:
        references = selected_references(data.get("reference_ids"))
    except BadRequest as error:
        return jsonify({"error": error.description}), 400

    return jsonify({
        "bibtex": format_references_as_bibtex(references),
        "count": len(references),
    })

@app.route("/export/bibtex", methods=["GET", "POST"])
def export_bibtex():
    references = (
        selected_references(request.form.getlist("reference_ids"))
        if request.method == "POST"
        else get_references()
    )

    return Response(
        format_references_as_bibtex(references),
        mimetype="application/x-bibtex",
        headers={"Content-Disposition": 'attachment; filename="references.bib"'},
    )
