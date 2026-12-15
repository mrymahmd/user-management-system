
from flask import Blueprint, abort, render_template
from flask_login import login_required

from extensions import db
from models import User

idor_bp = Blueprint("idor_lab", __name__, url_prefix="/users")


# INTENTIONALLY VULNERABLE: IDOR
@idor_bp.route("/<int:user_id>/card")
@login_required
def member_card(user_id):

    user = db.session.get(User, user_id)

    if user is None:
        abort(404)

    # Missing object-level authorization check

    return render_template(
        "member_card.html",
        user=user,
        title="Member card"
    )
