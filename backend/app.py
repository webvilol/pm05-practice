import os
from flask import Flask, session, redirect, url_for, flash
from dotenv import load_dotenv

load_dotenv()

def create_app():
    app = Flask(
        __name__,
        template_folder="templates",
        static_folder="../frontend/static",
        static_url_path="/static",
    )
    app.secret_key = os.environ["SECRET_KEY"]

    # blueprints
    from auth import auth_bp
    from student import student_bp
    from admin import admin_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(student_bp, url_prefix="/student")
    app.register_blueprint(admin_bp, url_prefix="/admin")

    @app.route("/")
    def index():
        if session.get("user_id"):
            if session.get("role") == "admin":
                return redirect(url_for("admin.panel"))
            return redirect(url_for("student.dashboard"))
        return redirect(url_for("auth.login"))

    @app.errorhandler(404)
    def not_found(e):
        return "Страница не найдена", 404

    return app


if __name__ == "__main__":
    create_app().run(debug=True)