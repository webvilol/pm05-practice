from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from datetime import date
from psycopg2 import errors as pg_errors
from db import query
from auth import login_required

student_bp = Blueprint("student", __name__)


@student_bp.route("/dashboard")
@login_required(role="student")
def dashboard():
    requests = query(
        """SELECT r.*, c.title AS course_title
           FROM requests r
           JOIN courses c ON c.id = r.course_id
           WHERE r.user_id = %s
           ORDER BY r.created_at DESC""",
        (session["user_id"],),
        fetchall=True,
    )
    return render_template("dashboard.html", requests=requests)


@student_bp.route("/requests/new", methods=["GET", "POST"])
@login_required(role="student")
def new_request():
    courses = query("SELECT * FROM courses WHERE is_active = TRUE ORDER BY title", fetchall=True)

    if request.method == "POST":
        errors = {}
        course_id = request.form.get("course_id")
        fmt = request.form.get("format")
        start_date = request.form.get("start_date")
        payment = request.form.get("payment_method")
        comment = (request.form.get("comment") or "").strip()

        if not course_id:
            errors["course_id"] = "Выберите курс"
        if fmt not in ("online", "offline", "hybrid"):
            errors["format"] = "Выберите формат"
        if not start_date or start_date < date.today().isoformat():
            errors["start_date"] = "Дата не в прошлом"
        if payment not in ("card", "sbp", "installment"):
            errors["payment_method"] = "Выберите оплату"
        if len(comment) > 500:
            errors["comment"] = "До 500 символов"

        if errors:
            return render_template("request_form.html", courses=courses, errors=errors, form=request.form), 400
        try:
            query(
                """INSERT INTO requests (user_id, course_id, format, start_date, payment_method, comment)
                   VALUES (%s, %s, %s, %s, %s, %s)""",
                (session["user_id"], course_id, fmt, start_date, payment, comment or None),
                commit=True,
            )
        except pg_errors.UniqueViolation:
            errors["course_id"] = "Заявка на этот курс и дату уже существует"
            return render_template("request_form.html", courses=courses, errors=errors, form=request.form), 400

        flash("Заявка создана", "success")
        return redirect(url_for("student.dashboard"))

    return render_template("request_form.html", courses=courses, errors={}, form={})