"""Authentication routes: register, login, logout."""

from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user
from sqlalchemy import or_

from extensions import db
from forms import (
    ForgotPasswordForm,
    LoginForm,
    RegistrationForm,
    ResetPasswordForm,
)
from models import User
from utils.email import send_password_reset

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(
            name=form.name.data.strip(),
            email=form.email.data.lower().strip(),
            username=form.username.data.lower().strip(),
            role="user",
            department_id=form.department_id.data,
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash("Account created. You can log in now.", "success")
        return redirect(url_for("auth.login"))
    return render_template("auth/register.html", form=form, title="Sign up")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    form = LoginForm()
    if form.validate_on_submit():
        identifier = form.username.data.strip()
        user = User.query.filter(
            or_(
                User.username == identifier.lower(),
                User.email == identifier.lower(),
            )
        ).first()

        locked_msg = (
            "This account is temporarily locked due to too many failed "
            "login attempts. Try again later."
        )
        invalid_msg = "Invalid username/email or password."

        if user is None:
            flash(invalid_msg, "danger")
            return render_template("auth/login.html", form=form, title="Log in")

        if user.is_locked():
            flash(locked_msg, "warning")
            return render_template("auth/login.html", form=form, title="Log in")

        if not user.check_password(form.password.data):
            user.register_failed_login()
            db.session.commit()
            if user.is_locked():
                minutes = current_app.config["LOCKOUT_MINUTES"]
                flash(
                    f"Too many failed attempts. Account locked for {minutes} minutes.",
                    "warning",
                )
            else:
                flash(invalid_msg, "danger")
            return render_template("auth/login.html", form=form, title="Log in")

        if not user.is_active:
            flash(
                "This account has been deactivated. Contact an admin.",
                "danger",
            )
            return render_template("auth/login.html", form=form, title="Log in")

        user.register_successful_login()
        db.session.commit()
        login_user(user, remember=form.remember.data)
        flash(f"Welcome back, {user.name}.", "success")
        next_page = request.args.get("next")
        if next_page and next_page.startswith("/") and not next_page.startswith("//"):
            return redirect(next_page)
        return redirect(url_for("main.dashboard"))

    return render_template("auth/login.html", form=form, title="Log in")


@auth_bp.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    form = ForgotPasswordForm()
    if form.validate_on_submit():
        email = form.email.data.lower().strip()
        user = User.query.filter_by(email=email).first()
        if user and user.is_active:
            token = user.generate_reset_token()
            reset_url = url_for("auth.reset_password", token=token, _external=True)
            send_password_reset(user, reset_url)
        flash(
            "If that email is registered, a reset link has been sent.",
            "info",
        )
        return redirect(url_for("auth.login"))
    return render_template(
        "auth/forgot_password.html", form=form, title="Forgot password"
    )


@auth_bp.route("/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token):
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    user = User.verify_reset_token(token)
    if user is None:
        flash("That reset link is invalid or has expired.", "danger")
        return redirect(url_for("auth.forgot_password"))

    form = ResetPasswordForm()
    if form.validate_on_submit():
        user.set_password(form.password.data)
        user.failed_login_attempts = 0
        user.lockout_until = None
        db.session.commit()
        flash("Password updated. You can log in now.", "success")
        return redirect(url_for("auth.login"))
    return render_template(
        "auth/reset_password.html", form=form, title="Reset password"
    )


@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))
