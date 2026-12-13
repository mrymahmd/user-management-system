"""Authorization helpers."""

from functools import wraps

from flask import abort
from flask_login import current_user


def admin_required(view):
    """Allow only authenticated admins. Everyone else gets HTTP 403."""

    @wraps(view)
    def wrapped(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            abort(403)
        if not current_user.is_active:
            abort(403)
        return view(*args, **kwargs)

    return wrapped
