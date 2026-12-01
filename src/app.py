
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
from services.doi_lookup import DoiLookupError, lookup_doi
from repositories.bibtex_formatter import (
    format_inproceeding_reference,
    format_article_reference,
    format_book_reference,
)

@app.route("/")
def index():
    filters = {
        "author": request.args.get("author", "").strip(),
        "year": request.args.get("year", "").strip(),
        "publication": request.args.get("publication", "").strip(),
    }
    all_references = get_references()
    references = filter_references(all_references, **filters)
    filters_active = any(filters.values())

    return render_template(
        "index.html",
        references=references,
        filters=filters,
        filters_active=filters_active,
    )


@app.route("/new_reference", methods=["GET", "POST"])
def new_reference():
    if request.method == "GET":
        return render_template("add_reference.html", form_data={}, editing=False)

    form_data = request.form
    try:
        reference_data = validate_reference(form_data)
    except ReferenceValidationError as error:
        flash(str(error))
        return render_template("add_reference.html", form_data=form_data, editing=False), 400

    if get_reference_type(reference_data["reference_type"]) is None:
        flash("Unsupported reference type. Choose book, article, or inproceedings.")
        return render_template("add_reference.html", form_data=form_data, editing=False), 400

    try:
        add_reference(**reference_data)
    except IntegrityError as error:
        db.session.rollback()
        if is_duplicate_citation_key(error):
            flash("The citation key is already in use.")
        else:
            flash(
                "Could not add reference because one or more values are invalid. "
                "Check the citation key and reference details."
            )
        return render_template("add_reference.html", form_data=form_data, editing=False), 400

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
        ), 400

    flash("DOI metadata retrieved. Review the fields before adding the reference.", "success")
    return render_template("add_reference.html", form_data=form_data, editing=False)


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
        return render_template(
            "add_reference.html",
            form_data=form_data,
            editing=True,
            reference_id=reference_id,
        )

    form_data = request.form
    try:
        reference_data = validate_reference(form_data)
    except ReferenceValidationError as error:
        flash(str(error))
        return render_template(
            "add_reference.html",
            form_data=form_data,
            editing=True,
            reference_id=reference_id,
        ), 400

    if get_reference_type(reference_data["reference_type"]) is None:
        flash("Unsupported reference type. Choose book, article, or inproceedings.")
        return render_template(
            "add_reference.html",
            form_data=form_data,
            editing=True,
            reference_id=reference_id,
        ), 400

    try:
        update_reference(reference_id, **reference_data)
    except IntegrityError as error:
        db.session.rollback()
        if is_duplicate_citation_key(error):
            flash("The citation key is already in use.")
        else:
            flash(
                "Could not update reference because one or more values are invalid. "
                "Check the citation key and reference details."
            )
        return render_template(
            "add_reference.html",
            form_data=form_data,
            editing=True,
            reference_id=reference_id,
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
