from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import Length, EqualTo, Email, DataRequired, ValidationError
from market.models import User


class RegisterForm(FlaskForm):
    def validate_username(self, username_to_check):
        user = User.query.filter_by(username=username_to_check.data).first()
        if user:
            raise ValidationError('Username already exists! Please try a different username')

    def validate_email_address(self, email_address_to_check):
        email_address = User.query.filter_by(email_address=email_address_to_check.data).first()
        if email_address:
            raise ValidationError('Email Address already exists! Please try a different email address')

    username = StringField(label='User Name:', validators=[Length(min=2, max=30), DataRequired()])
    email_address = StringField(label='Email Address:', validators=[Email(), DataRequired()])
    password1 = PasswordField(label='Password:', validators=[Length(min=6), DataRequired()])
    password2 = PasswordField(label='Confirm Password:', validators=[EqualTo('password1'), DataRequired()])
    submit = SubmitField(label='Create Account')

class AddressForm(FlaskForm):
    address = StringField(label='Address:', validators=[Length(max=255), DataRequired()])
    city = StringField(label='City:', validators=[Length(max=50), DataRequired()])
    state = StringField(label='state:', validators=[Length(max=50), DataRequired()])
    pincode = StringField(label='pincode:', validators=[Length(max=50), DataRequired()])
    phone_number = StringField(label='phone_number:', validators=[Length(max=10), DataRequired()])
    submit = SubmitField(label='Save Address')


class LoginForm(FlaskForm):
    username = StringField(label='User Name:', validators=[DataRequired()])
    password = PasswordField(label='Password:', validators=[DataRequired()])
    submit = SubmitField(label='Sign in')

class CartItemForm(FlaskForm):
    submit = SubmitField(label='Add to Cart')

class SellItemForm(FlaskForm):
    submit = SubmitField(label='Sell Item!')

class SearchItems(FlaskForm):
    search_word = StringField(label='Search For Items')
    submit = SubmitField(label='Search')