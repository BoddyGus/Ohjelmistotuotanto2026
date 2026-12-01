
from flask import render_template, jsonify, request, flash, redirect, url_for, Response, abort
from sqlalchemy.exc import IntegrityError
from db_helper import reset_db
from repositories.reference_repository import (
    get_references,
    filter_references,
    add_reference,
    get_reference,
    delete_reference,
    update_reference,
)

from reference_validation import (
    ReferenceValidationError,
    is_duplicate_citation_key,
    validate_reference,
)
from reference_types import get_reference_type
from config import app, db, test_env
from repositories.bibtex_formatter import (
    format_inproceeding_reference,
    format_article_reference,
    format_book_reference,
)

from repositories.tag_repository import (
    create_tag,
    get_tags,
    get_tags_for_reference,
    set_tags_for_reference,
)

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

@app.route("/")
def index():
    filters = {
        "author": request.args.get("author", "").strip(),
        "year": request.args.get("year", "").strip(),
        "publication": request.args.get("publication", "").strip(),
        "tag_id": request.args.get("tag_id", type=int),
    }
    all_references = get_references()
    references = filter_references(all_references, **filters)
    filters_active = any(filters.values())

    return render_template(
        "index.html",
        references=references,
        filters=filters,
        filters_active=filters_active,
        tags=get_tags(),
    )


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
        new_tag_name = form_data.get("new_tag", "").strip()
        if new_tag_name:
            selected_tag_ids.append(create_tag(new_tag_name))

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
        new_tag_name = form_data.get("new_tag", "").strip()
        if new_tag_name:
            selected_tag_ids.append(create_tag(new_tag_name))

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


@app.route("/export/bibtex")
def export_bibtex():
    formatters = {
        "inproceedings": format_inproceeding_reference,
        "article": format_article_reference,
        "book": format_book_reference,
    }

    entries = []
    for reference in get_references():
        formatter = formatters.get(reference.type)
        if formatter is None:
            abort(500, description=f"Unsupported reference type: {reference.type}")
        entries.append(formatter(reference))

    return Response(
        "\n\n".join(entries),
        mimetype="application/x-bibtex",
        headers={"Content-Disposition": 'attachment; filename="references.bib"'},
    )
