from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from db import query
from auth import login_required

admin_bp = Blueprint("admin", __name__)

ALLOWED_TRANSITIONS = {
    "new": {"in_progress", "rejected"},
    "in_progress": {"enrolled", "rejected"},
    "enrolled": set(),
    "rejected": set(),
}


@admin_bp.route("/")
@login_required(role="admin")
def panel():
    status = request.args.get("status") or ""
    page = max(int(request.args.get("page", 1)), 1)
    per_page = 10

    where, params = "", []
    if status in ("new", "in_progress", "enrolled", "rejected"):
        where = "WHERE r.status = %s"
        params.append(status)

    total = query(f"SELECT COUNT(*) AS c FROM requests r {where}", params, fetchone=True)["c"]
    rows = query(
        f"""SELECT r.*, c.title AS course_title, u.full_name AS student_name
            FROM requests r
            JOIN courses c ON c.id = r.course_id
            JOIN users u ON u.id = r.user_id
            {where}
            ORDER BY r.created_at DESC
            LIMIT %s OFFSET %s""",
        params + [per_page, (page - 1) * per_page],
        fetchall=True,
    )
    pages = (total + per_page - 1) // per_page
    return render_template("admin.html", requests=rows, status=status, page=page, pages=pages, total=total)


@admin_bp.route("/requests/<int:req_id>/status", methods=["POST"])
@login_required(role="admin")
def change_status(req_id):
    new_status = request.form.get("status")
    req = query("SELECT status FROM requests WHERE id = %s", (req_id,), fetchone=True)
    if not req:
        return "Заявка не найдена", 404
    if new_status not in ALLOWED_TRANSITIONS.get(req["status"], set()):
        flash("Недопустимый переход статуса", "error")
        return redirect(url_for("admin.panel"))

    query("UPDATE requests SET status = %s, updated_at = NOW() WHERE id = %s", (new_status, req_id), commit=True)
    query(
        """INSERT INTO status_history (request_id, old_status, new_status, changed_by)
           VALUES (%s, %s, %s, %s)""",
        (req_id, req["status"], new_status, session["user_id"]),
        commit=True,
    )
    flash("Статус обновлён", "success")
    return redirect(url_for("admin.panel"))