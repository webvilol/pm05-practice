import re
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from psycopg2 import errors as pg_errors
from db import query

auth_bp = Blueprint("auth", __name__)

LOGIN_RE = re.compile(r"^[A-Za-z0-9_]{4,20}$")
PHONE_RE = re.compile(r"^\+?[0-9]{10,11}$")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_registration(form):
    """Возвращает dict ошибок {поле: сообщение}."""
    errors = {}
    login = (form.get("login") or "").strip()
    password = form.get("password") or ""
    password2 = form.get("password2") or ""
    full_name = (form.get("full_name") or "").strip()
    phone = (form.get("phone") or "").strip()
    email = (form.get("email") or "").strip()

    if not LOGIN_RE.match(login):
        errors["login"] = "Логин: 4–20 символов, латиница, цифры, _"
    elif query("SELECT 1 FROM users WHERE login = %s", (login,), fetchone=True):
        errors["login"] = "Логин занят"

    if len(password) < 6 or not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
        errors["password"] = "Пароль: мин. 6 символов, буквы и цифры"
    if password != password2:
        errors["password2"] = "Пароли не совпадают"

    if not (2 <= len(full_name) <= 100):
        errors["full_name"] = "Укажите ФИО (2–100 символов)"
    if not PHONE_RE.match(phone):
        errors["phone"] = "Неверный формат телефона"
    if not EMAIL_RE.match(email):
        errors["email"] = "Неверный email"

    return errors


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        errors = validate_registration(request.form)
        if errors:
            return render_template("register.html", errors=errors, form=request.form), 400

        try:
            query(
                """INSERT INTO users (login, password_hash, full_name, phone, email, role)
                   VALUES (%s, %s, %s, %s, %s, 'student')""",
                (
                    request.form["login"].strip(),
                    generate_password_hash(request.form["password"]),
                    request.form["full_name"].strip(),
                    request.form["phone"].strip(),
                    request.form["email"].strip(),
                ),
                commit=True,
            )
        except pg_errors.UniqueViolation:
            return render_template(
                "register.html",
                errors={"login": "Логин занят"},
                form=request.form,
            ), 400
        flash("Регистрация успешна, войдите", "success")
        return redirect(url_for("auth.login"))

    return render_template("register.html", errors={}, form={})


@auth_bp.route("/api/check-login")
def api_check_login():
    """AJAX-проверка уникальности логина для формы регистрации."""
    login = (request.args.get("login") or "").strip()

    if not LOGIN_RE.match(login):
        return jsonify({"valid": False, "available": False})

    exists = query("SELECT 1 FROM users WHERE login = %s", (login,), fetchone=True)
    return jsonify({"valid": True, "available": not exists})


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        login_ = (request.form.get("login") or "").strip()
        password = request.form.get("password") or ""
        user = query("SELECT * FROM users WHERE login = %s", (login_,), fetchone=True)

        # единое сообщение — не раскрываем, что именно неверно
        if not user or not check_password_hash(user["password_hash"], password):
            return render_template("login.html", error="Неверный логин или пароль", login=login_), 401

        session.clear()
        session["user_id"] = user["id"]
        session["role"] = user["role"]
        session["full_name"] = user["full_name"]

        if user["role"] == "admin":
            return redirect(url_for("admin.panel"))
        return redirect(url_for("student.dashboard"))

    return render_template("login.html", error=None, login="")


@auth_bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))


def login_required(role=None):
    """Декоратор для защиты маршрутов."""
    from functools import wraps
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if not session.get("user_id"):
                return redirect(url_for("auth.login"))
            if role and session.get("role") != role:
                return "Доступ запрещён", 403
            return f(*args, **kwargs)
        return wrapper
    return decorator