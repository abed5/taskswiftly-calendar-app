from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, ValidationError
from wtforms.validators import DataRequired, Length, Email, EqualTo

def validate_unique(self):
    with self.app.app_context():
        if self.models.User.query.filter_by(name="admin").first():
            raise ValidationError('Username already exists')

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
"""
class RegisterForm(FlaskForm):
    def __init__(self, models):
        super(RegisterForm, self).__init__()
        self.models = models
    username = StringField(
        'username',
        validators=[DataRequired(), Length(min=3, max=25), validate_unique(self.models)]
    )
    email = StringField(
        'email',
        validators=[DataRequired(), Email(message=None), Length(min=6, max=40)]
    )
    password = PasswordField(
        'password',
        validators=[DataRequired(), Length(min=6, max=25)]
    )
    confirm = PasswordField(
        'Repeat password',
        validators=[
            DataRequired(), EqualTo('password', message='Passwords must match.')
        ]
    )
"""


class RegisterForm(FlaskForm):
    def __init__(self, models, app):
        super(RegisterForm, self).__init__()
        self.models = models
        self.app = app
        self.initialize_validators()

    username = StringField('username')
    email = StringField('email')
    password = PasswordField('password')
    confirm = PasswordField('repeat Password')

    def initialize_validators(self):
        self.username.validators = [
            DataRequired(),
            Length(min=3, max=25),
            validate_unique(self)
        ]
        self.email.validators = [
            DataRequired(),
            Email(message=None),
            Length(min=6, max=40)
        ]
        self.password.validators = [
            DataRequired(),
            Length(min=6, max=25)
        ]
        self.confirm.validators = [
            DataRequired(),
            EqualTo('password', message='Passwords must match.')
        ]

    
    
