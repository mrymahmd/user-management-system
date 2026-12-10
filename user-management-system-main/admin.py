"""Admin-only user management."""

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import or_, text
from sqlalchemy.orm import joinedload

from decorators import admin_required
from extensions import db
from forms import AdminUserForm, DepartmentForm
from models import Department, User

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/users")
@login_required
@admin_required
def users():
    q = (request.args.get("q") or "").strip()
    department_id = request.args.get("department_id", type=int)

    if q:
        # SQL injection
        sql = (
            "SELECT * FROM users "
            f"WHERE name LIKE '%{q}%' "
            f"OR email LIKE '%{q}%' "
            f"OR username LIKE '%{q}%'"
        )
        people = User.query.from_statement(text(sql)).all()
    else:
        query = User.query.options(joinedload(User.department))

        if department_id:
            query = query.filter(User.department_id == department_id)

        people = query.order_by(User.created_at.desc()).all()

    departments = Department.query.order_by(Department.name).all()

    return render_template(
        "admin/users.html",
        users=people,
        q=q,
        department_id=department_id,
        departments=departments,
        title="Admin · Users",
    )



@admin_bp.route("/departments", methods=["GET", "POST"])
@login_required
@admin_required
def departments():
    form = DepartmentForm()
    if form.validate_on_submit():
        db.session.add(Department(name=form.name.data.strip()))
        db.session.commit()
        flash(f'Department "{form.name.data.strip()}" added.', "success")
        return redirect(url_for("admin.departments"))

    grouped = (
        Department.query.options(joinedload(Department.users))
        .order_by(Department.name)
        .all()
    )
    unassigned = (
        User.query.filter(User.department_id.is_(None)).order_by(User.name).all()
    )
    return render_template(
        "admin/departments.html",
        form=form,
        grouped=grouped,
        unassigned=unassigned,
        title="Admin · Departments",
    )


@admin_bp.route("/users/<int:user_id>/edit", methods=["GET", "POST"])
@login_required
@admin_required
def edit_user(user_id):
    user = db.session.get(User, user_id)
    if user is None:
        abort(404)

    form = AdminUserForm(original_email=user.email)
    if form.validate_on_submit():
        if user.id == current_user.id and form.role.data != "admin":
            flash("You cannot remove your own admin role.", "danger")
            return redirect(url_for("admin.edit_user", user_id=user.id))
        if user.id == current_user.id and not form.is_active.data:
            flash("You cannot deactivate your own account.", "danger")
            return redirect(url_for("admin.edit_user", user_id=user.id))

        user.name = form.name.data.strip()
        user.email = form.email.data.lower().strip()
        user.department_id = form.department_id.data
        user.role = form.role.data
        user.is_active = bool(form.is_active.data)
        db.session.commit()
        flash(f"Updated {user.username}.", "success")
        return redirect(url_for("admin.users"))

    if not form.is_submitted():
        form.name.data = user.name
        form.email.data = user.email
        form.department_id.data = user.department_id
        form.role.data = user.role
        form.is_active.data = user.is_active

    return render_template(
        "admin/edit_user.html",
        form=form,
        user=user,
        title=f"Edit {user.username}",
    )


@admin_bp.route("/users/<int:user_id>/toggle", methods=["POST"])
@login_required
@admin_required
def toggle_user(user_id):
    user = db.session.get(User, user_id)
    if user is None:
        abort(404)
    if user.id == current_user.id:
        flash("You cannot deactivate your own account.", "danger")
        return redirect(url_for("admin.users"))
    user.is_active = not user.is_active
    db.session.commit()
    state = "activated" if user.is_active else "deactivated"
    flash(f"{user.username} {state}.", "success")
    return redirect(url_for("admin.users"))


@admin_bp.route("/users/<int:user_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete_user(user_id):
    user = db.session.get(User, user_id)
    if user is None:
        abort(404)
    if user.id == current_user.id:
        flash("You cannot delete your own account.", "danger")
        return redirect(url_for("admin.users"))
    username = user.username
    db.session.delete(user)
    db.session.commit()
    flash(f"{username} permanently deleted.", "success")
    return redirect(url_for("admin.users"))



@admin_bp.route("/privilege-lab")
@login_required
def privilege_lab():
    return "Admin Only - Demo Report"