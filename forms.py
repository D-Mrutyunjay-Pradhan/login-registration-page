import re

from flask_wtf import FlaskForm
from wtforms import BooleanField, PasswordField, StringField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError


def validate_password(form, field):
    password = field.data or ""
    checks = [
        (len(password) >= 8, "at least 8 characters"),
        (re.search(r"[A-Z]", password), "one uppercase letter"),
        (re.search(r"[a-z]", password), "one lowercase letter"),
        (re.search(r"\d", password), "one number"),
        (re.search(r"[^A-Za-z0-9]", password), "one special character"),
    ]
    missing = [label for valid, label in checks if not valid]
    if missing:
        raise ValidationError("Password must include " + ", ".join(missing) + ".")


class LoginForm(FlaskForm):
    email = StringField("Email address", validators=[DataRequired(), Email(), Length(max=150)])
    password = PasswordField("Password", validators=[DataRequired()])
    remember = BooleanField("Remember me")
    submit = SubmitField("Sign in")


class RegistrationForm(FlaskForm):
    full_name = StringField("Full name", validators=[DataRequired(), Length(min=2, max=100)])
    email = StringField("Email address", validators=[DataRequired(), Email(), Length(max=150)])
    password = PasswordField("Password", validators=[DataRequired(), validate_password])
    confirm_password = PasswordField(
        "Confirm password", validators=[DataRequired(), EqualTo("password", message="Passwords must match.")]
    )
    terms = BooleanField("I agree to the terms and conditions", validators=[DataRequired()])
    submit = SubmitField("Create account")
