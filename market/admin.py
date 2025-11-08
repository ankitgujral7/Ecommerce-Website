from flask_admin import Admin, BaseView, expose
from flask_admin.contrib.sqla import ModelView
from flask_admin.form import SecureForm
from wtforms import StringField, IntegerField
from wtforms.validators import DataRequired, NumberRange
from flask_login import current_user
from flask import redirect, url_for
from market import app, db
from market.models import Item, User, Order
# --- Secure admin view ---
class SecureModelView(ModelView):
    """Only accessible to admin user"""
    def is_accessible(self):
        return current_user.is_authenticated and current_user.username == "admin"

    def inaccessible_callback(self, name, **kwargs):
        return redirect(url_for('login_page', next=url_for('admin.index')))

# --- Custom form for Item ---
class ItemForm(SecureForm):
    name = StringField('Name', validators=[DataRequired()])
    barcode = StringField('Barcode', validators=[DataRequired()])
    price = IntegerField('Price', validators=[DataRequired(), NumberRange(min=0)], default=0)
    stock = IntegerField('Stock',default=0)
    description = StringField('Description', default='')
    image_url = StringField('image_url', default='')

# --- Item Admin ---
class ItemAdmin(SecureModelView):
    form = ItemForm
    column_list = ('id', 'name', 'price', 'stock', 'description', 'barcode')
    column_editable_list = ['stock', 'price','image_url']
    column_searchable_list = ('name',)
    column_filters = ('price', 'stock')

class CustomOrderView(BaseView):
    @expose('/')
    def index(self):
        orders = Order.query.order_by(Order.created_at.desc()).all()
        return self.render('admin/orders.html', orders=orders)

    def is_accessible(self):
        return current_user.is_authenticated and current_user.username == "admin"

    def inaccessible_callback(self, name, **kwargs):
        return redirect(url_for('login_page', next=url_for('admin.index')))


# --- Initialize Flask-Admin ---
admin = Admin(app, name='Market Admin', template_mode='bootstrap4')
admin.add_view(ItemAdmin(Item, db.session))
admin.add_view(SecureModelView(User, db.session))
admin.add_view(CustomOrderView(name='Orders', endpoint='orders'))

