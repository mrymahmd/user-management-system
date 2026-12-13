"""Public and authenticated landing pages."""

from flask import Blueprint, redirect, render_template, url_for
from flask_login import current_user, login_required

from models import User

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    return redirect(url_for("auth.login"))


@main_bp.route("/dashboard")
@login_required
def dashboard():
    colleagues = []
    if current_user.department_id:
        colleagues = (
            User.query.filter_by(
                department_id=current_user.department_id, is_active=True
            )
            .order_by(User.name)
            .all()
        )
    return render_template(
        "dashboard.html",
        title="Dashboard",
        colleagues=colleagues,
    )


@main_bp.route("/department")
@login_required
def department():
    if not current_user.department_id:
        return render_template(
            "department.html",
            title="My department",
            members=[],
            department=None,
        )
    members = (
        User.query.filter_by(department_id=current_user.department_id)
        .order_by(User.name)
        .all()
    )
    return render_template(
        "department.html",
        title="My department",
        members=members,
        department=current_user.department,
    )
