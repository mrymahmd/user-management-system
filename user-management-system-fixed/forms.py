"""WTForms for registration, login, profile, admin, and password reset."""

from flask_wtf import FlaskForm
from wtforms import (
    BooleanField,
    PasswordField,
    SelectField,
    StringField,
    SubmitField,
)
from wtforms.validators import (
    DataRequired,
    Email,
    EqualTo,
    Length,
    Optional,
    Regexp,
    ValidationError,
)

from models import ROLES, Department, User


def department_choices():
    return [
        (dept.id, dept.name)
        for dept in Department.query.order_by(Department.name).all()
    ]

USERNAME_RE = r"^[A-Za-z0-9_.-]+$"


class RegistrationForm(FlaskForm):
    name = StringField(
        "Full name",
        validators=[DataRequired(), Length(min=2, max=120)],
    )
    email = StringField(
        "Email",
        validators=[DataRequired(), Email(), Length(max=255)],
    )
    username = StringField(
        "Username",
        validators=[
            DataRequired(),
            Length(min=3, max=80),
            Regexp(
                USERNAME_RE,
                message="Username may only contain letters, numbers, dots, hyphens, and underscores.",
            ),
        ],
    )
    password = PasswordField(
        "Password",
        validators=[
            DataRequired(),
            Length(min=8, max=128, message="Password must be at least 8 characters."),
        ],
    )
    confirm_password = PasswordField(
        "Confirm password",
        validators=[
            DataRequired(),
            EqualTo("password", message="Passwords must match."),
        ],
    )
    department_id = SelectField(
        "Department",
        coerce=int,
        validators=[DataRequired(message="Choose a department.")],
    )
    # Displayed as a fixed default. Server always assigns "user" on signup
    # so visitors cannot self-promote to admin.
    role = SelectField(
        "Role",
        choices=[("user", "User")],
        default="user",
    )
    submit = SubmitField("Create account")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.department_id.choices = department_choices()

    def validate_email(self, field):
        if User.query.filter_by(email=field.data.lower().strip()).first():
            raise ValidationError("That email is already registered.")

    def validate_username(self, field):
        if User.query.filter_by(username=field.data.lower().strip()).first():
            raise ValidationError("That username is already taken.")


class LoginForm(FlaskForm):
    username = StringField(
        "Username or email",
        validators=[DataRequired(), Length(max=255)],
    )
    password = PasswordField("Password", validators=[DataRequired()])
    remember = BooleanField("Remember me")
    submit = SubmitField("Log in")


class ProfileForm(FlaskForm):
    name = StringField(
        "Full name",
        validators=[DataRequired(), Length(min=2, max=120)],
    )
    email = StringField(
        "Email",
        validators=[DataRequired(), Email(), Length(max=255)],
    )
    department_id = SelectField(
        "Department",
        coerce=int,
        validators=[DataRequired(message="Choose a department.")],
    )
    current_password = PasswordField(
        "Current password",
        validators=[Optional()],
    )
    new_password = PasswordField(
        "New password",
        validators=[
            Optional(),
            Length(min=8, max=128, message="Password must be at least 8 characters."),
        ],
    )
    confirm_new_password = PasswordField(
        "Confirm new password",
        validators=[
            EqualTo("new_password", message="New passwords must match."),
        ],
    )
    submit = SubmitField("Save changes")

    def __init__(self, original_email, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.original_email = original_email
        self.department_id.choices = department_choices()

    def validate_email(self, field):
        email = field.data.lower().strip()
        if email != self.original_email.lower() and User.query.filter_by(
            email=email
        ).first():
            raise ValidationError("That email is already registered.")


class ForgotPasswordForm(FlaskForm):
    email = StringField(
        "Email",
        validators=[DataRequired(), Email(), Length(max=255)],
    )
    submit = SubmitField("Send reset link")


class ResetPasswordForm(FlaskForm):
    password = PasswordField(
        "New password",
        validators=[
            DataRequired(),
            Length(min=8, max=128, message="Password must be at least 8 characters."),
        ],
    )
    confirm_password = PasswordField(
        "Confirm new password",
        validators=[
            DataRequired(),
            EqualTo("password", message="Passwords must match."),
        ],
    )
    submit = SubmitField("Reset password")


class AdminUserForm(FlaskForm):
    name = StringField(
        "Full name",
        validators=[DataRequired(), Length(min=2, max=120)],
    )
    email = StringField(
        "Email",
        validators=[DataRequired(), Email(), Length(max=255)],
    )
    department_id = SelectField(
        "Department",
        coerce=int,
        validators=[DataRequired(message="Choose a department.")],
    )
    role = SelectField(
        "Role",
        choices=[(r, r.title()) for r in ROLES],
        validators=[DataRequired()],
    )
    is_active = BooleanField("Active account")
    submit = SubmitField("Update user")

    def __init__(self, original_email, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.original_email = original_email
        self.department_id.choices = department_choices()

    def validate_email(self, field):
        email = field.data.lower().strip()
        if email != self.original_email.lower() and User.query.filter_by(
            email=email
        ).first():
            raise ValidationError("That email is already registered.")


class DepartmentForm(FlaskForm):
    name = StringField(
        "Department name",
        validators=[DataRequired(), Length(min=2, max=80)],
    )
    submit = SubmitField("Add department")

    def validate_name(self, field):
        name = field.data.strip()
        if Department.query.filter(Department.name.ilike(name)).first():
            raise ValidationError("That department already exists.")
