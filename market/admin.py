from flask_admin.contrib.sqla import ModelView
from market.models import Item, User, Order
from market import admin, db,app
from flask_admin.contrib.sqla import ModelView
from flask import redirect, url_for
from flask_login import current_user  
from flask_admin import Admin
from flask_admin import AdminIndexView
from wtforms import StringField, IntegerField
from wtforms.validators import DataRequired, NumberRange
from flask_admin.form import SecureForm

class VesslAdminIndexView(AdminIndexView):
    def is_accessible(self):
        return current_user.is_authenticated and current_user.username == 'admin'

    def inaccessible_callback(self, name, **kwargs):
        return redirect(url_for('login_page'))

class SecureModelView(ModelView):
    
    def is_accessible(self):
        return current_user.is_authenticated and current_user.username == 'admin'

    def inaccessible_callback(self, name, **kwargs):
        return redirect(url_for('login_page'))

class ItemForm(SecureForm):
    name = StringField('Name', validators=[DataRequired()])
    barcode = StringField('Barcode', validators=[DataRequired()])
    price = IntegerField('Price', validators=[DataRequired(), NumberRange(min=0)], default=0)
    stock = IntegerField('Stock',default=0)
    description = StringField('Description', default='')
    image_url = StringField('image_url', default='')

class UserModelView(SecureModelView):
    column_searchable_list = ['username', 'email_address']
    column_filters = ['username', 'email_address']

class ItemModelView(SecureModelView):
    form = ItemForm
    column_searchable_list = ['name', 'barcode', 'description']
    column_filters = ['name', 'barcode', 'description', 'price', 'stock']
    column_editable_list = ['price', 'stock']

class OrderModelView(SecureModelView):
    can_create = True
    can_edit = True
    can_delete = True
    column_searchable_list = ['id', 'user_id']
    column_filters = ['user_id']
    column_editable_list = ['status']

from flask_admin import BaseView, expose

class CustomOrderView(BaseView):
    @expose('/')
    def index(self):
        orders = Order.query.order_by(Order.created_at.desc()).all()
        return self.render('admin/orders.html', orders=orders)

    def is_accessible(self):
        return current_user.is_authenticated and current_user.username == "admin"

    def inaccessible_callback(self, name, **kwargs):
        return redirect(url_for('login_page', next=url_for('.index')))


admin = Admin(app, name='Market Admin', template_mode='bootstrap4', index_view=VesslAdminIndexView())
admin.add_view(ItemModelView(Item, db.session))
admin.add_view(UserModelView(User, db.session))
admin.add_view(CustomOrderView(name='Orders', endpoint='custom_orders', menu_icon_type='fa', menu_icon_value='fa-shopping-cart'))
