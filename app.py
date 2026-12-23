import os
import re
from urllib.parse import urljoin, urlparse

from flask import Flask, flash, redirect, render_template, request, url_for
from flask_login import LoginManager, current_user, login_required, login_user, logout_user
from flask_wtf.csrf import CSRFProtect
from sqlalchemy.exc import IntegrityError, OperationalError

from config import Config
from forms import LoginForm, RegistrationForm
from models import User, db

login_manager = LoginManager()
csrf = CSRFProtect()
login_manager.login_view = "login"
login_manager.login_message = "Please sign in to access your dashboard."
login_manager.login_message_category = "info"


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)
    os.makedirs(app.instance_path, exist_ok=True)
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    with app.app_context():
        try:
            db.create_all()
        except OperationalError:
            app.logger.exception("Database is unavailable during startup")

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    @app.context_processor
    def inject_year():
        from datetime import datetime
        return {"current_year": datetime.now().year}

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("404.html"), 404

    @app.errorhandler(500)
    def server_error(_error):
        db.session.rollback()
        return render_template("500.html"), 500

    @app.route("/", methods=["GET", "POST"])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard"))
        form = LoginForm()
        if form.validate_on_submit():
            user = db.session.scalar(db.select(User).where(User.email == form.email.data.strip().lower()))
            if user and user.check_password(form.password.data):
                login_user(user, remember=form.remember.data)
                next_page = request.args.get("next")
                if next_page and is_safe_url(next_page):
                    return redirect(next_page)
                flash("Welcome back! You are signed in.", "success")
                return redirect(url_for("dashboard"))
            flash("Invalid email or password.", "danger")
        return render_template("login.html", form=form)

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard"))
        form = RegistrationForm()
        if form.validate_on_submit():
            email = form.email.data.strip().lower()
            if db.session.scalar(db.select(User).where(User.email == email)):
                form.email.errors.append("An account with this email already exists.")
            else:
                user = User(full_name=form.full_name.data.strip(), email=email)
                user.set_password(form.password.data)
                try:
                    db.session.add(user)
                    db.session.commit()
                except IntegrityError:
                    db.session.rollback()
                    flash("An account with this email already exists.", "danger")
                except OperationalError:
                    db.session.rollback()
                    flash("We could not reach the database. Please try again later.", "danger")
                else:
                    flash("Account created successfully. Please sign in.", "success")
                    return redirect(url_for("login"))
        return render_template("register.html", form=form)

# Dashboard route - protected user dashboard
    @app.route("/dashboard")
    @login_required
    def dashboard():
        return render_template("dashboard.html", user=current_user)

    @app.post("/logout")
    @login_required
    def logout():
        logout_user()
        flash("You have been signed out safely.", "success")
        return redirect(url_for("login"))

    @app.route("/forgot-password")
    def forgot_password():
        smtp_configured = bool(app.config.get("MAIL_SERVER"))
        return render_template("forgot_password.html", smtp_configured=smtp_configured)

    return app


def is_safe_url(target):
    host_url = urlparse(request.host_url)
    redirect_url = urlparse(urljoin(request.host_url, target))
    return redirect_url.scheme in {"http", "https"} and host_url.netloc == redirect_url.netloc


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
