from market import db, login_manager
from market import bcrypt
from flask_login import UserMixin
from flask import flash
from datetime import datetime

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(db.Model, UserMixin):
    id = db.Column(db.Integer(), primary_key=True)
    username = db.Column(db.String(length=30), nullable=False, unique=True)
    email_address = db.Column(db.String(length=50), nullable=False, unique=True)
    password_hash = db.Column(db.String(length=60), nullable=False)
    budget = db.Column(db.Integer(), nullable=False, default=1000)


    @property
    def prettier_budget(self):
        if len(str(self.budget)) >= 4:
            return f'{str(self.budget)[:-3]},{str(self.budget)[-3:]}$'
        else:
            return f"{self.budget}$"

    @property
    def password(self):
        return self.password

    @password.setter
    def password(self, plain_text_password):
        self.password_hash = bcrypt.generate_password_hash(plain_text_password).decode('utf-8')

    def check_password_correction(self, attempted_password):
        return bcrypt.check_password_hash(self.password_hash, attempted_password)


class Item(db.Model):
    id = db.Column(db.Integer(), primary_key=True)
    name = db.Column(db.String(length=30), nullable=False, unique=True)
    price = db.Column(db.Integer(), nullable=False)
    barcode = db.Column(db.String(length=12), nullable=False, unique=True)
    description = db.Column(db.String(length=1024), nullable=False, unique=True)
    stock = db.Column(db.Integer(), nullable=False, default=0)
    image_url = db.Column(db.String(length=255), nullable=True)
    def __repr__(self):
        return f'Item {self.name}'
    
    
    def item_in_stock(self, item_obj):
        return item_obj.stock > 0



class Cart(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    item_id = db.Column(db.Integer, db.ForeignKey('item.id'))
    quantity = db.Column(db.Integer, default=1)

    user = db.relationship('User', backref='cart_entries')
    item = db.relationship('Item')

    @staticmethod
    def add_to_cart(user, item_obj):
        """Add an item to the user's cart. If already present, increment quantity."""
        cart_item = Cart.query.filter_by(user_id=user.id, item_id=item_obj.id).first()

        if cart_item:
            if (item_obj.stock - cart_item.quantity) > 0:
                cart_item.quantity += 1
            else:
                flash(f"Only {item_obj.stock} Item not in stock", category="danger")
        else:
            new_entry = Cart(user_id=user.id, item_id=item_obj.id, quantity=1)
            db.session.add(new_entry)

        db.session.commit()

    @staticmethod
    def remove_from_cart(user, item_obj):
        """Remove an item from the user's cart. Decrease quantity or delete if 1 left."""
        cart_item = Cart.query.filter_by(user_id=user.id, item_id=item_obj.id).first()

        if cart_item:
            if cart_item.quantity > 1:
                cart_item.quantity -= 1
            else:
                db.session.delete(cart_item)

            db.session.commit()


class UserDetails(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    address = db.Column(db.String(255), nullable=False)
    city = db.Column(db.String(50), nullable=False)
    state = db.Column(db.String(50), nullable=False)
    pincode = db.Column(db.String(10), nullable=False)
    phone_number = db.Column(db.String(15), nullable=False)

    user = db.relationship('User', backref='userDetails')
    def __repr__(self):
        return f"<UserDetails {self.user.username}>"
    
class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    total_amount = db.Column(db.Float, nullable=False)
    razorpay_order_id = db.Column(db.String(100), nullable=False)
    razorpay_payment_id = db.Column(db.String(100), nullable=True)
    razorpay_signature = db.Column(db.String(200), nullable=True)
    status = db.Column(db.String(50), nullable=False, default='Pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    address_id = db.Column(db.Integer, db.ForeignKey('user_details.id'), nullable=True)

    user = db.relationship('User', backref='orders', lazy=True)
    order_items = db.relationship('OrderItem', backref='order', lazy=True)
    address = db.relationship('UserDetails', backref='orders', lazy=True)

    def __repr__(self):
        return f"<Order {self.id} by User {self.user_id}>"
    
class OrderItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'), nullable=False)
    item_id = db.Column(db.Integer, db.ForeignKey('item.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    price = db.Column(db.Float, nullable=False)

    item = db.relationship('Item')

    def __repr__(self):
        return f"<OrderItem {self.item.name} x {self.quantity}>"