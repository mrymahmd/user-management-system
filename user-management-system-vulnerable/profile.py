"""User profile: view and edit name, email, and password."""

from flask import Blueprint, flash, redirect, render_template, url_for
from flask_login import current_user, login_required

from extensions import db
from forms import ProfileForm

profile_bp = Blueprint("profile", __name__, url_prefix="/profile")


@profile_bp.route("/", methods=["GET", "POST"])
@login_required
def view_profile():
    form = ProfileForm(original_email=current_user.email)
    if form.validate_on_submit():
        if form.new_password.data:
            if not form.current_password.data:
                form.current_password.errors.append(
                    "Enter your current password to set a new one."
                )
                return render_template(
                    "profile.html", form=form, title="Profile"
                )
            if not current_user.check_password(form.current_password.data):
                form.current_password.errors.append(
                    "Current password is incorrect."
                )
                return render_template(
                    "profile.html", form=form, title="Profile"
                )
            current_user.set_password(form.new_password.data)

        current_user.name = form.name.data.strip()
        current_user.email = form.email.data.lower().strip()
        current_user.department_id = form.department_id.data
        db.session.commit()
        flash("Profile updated.", "success")
        return redirect(url_for("profile.view_profile"))

    if not form.is_submitted():
        form.name.data = current_user.name
        form.email.data = current_user.email
        form.department_id.data = current_user.department_id

    return render_template("profile.html", form=form, title="Profile")
