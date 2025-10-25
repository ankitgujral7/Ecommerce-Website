from market import app
from flask import render_template, redirect, url_for, flash, request
from market.models import Item, User, Cart
from market.forms import RegisterForm, LoginForm, CartItemForm, SellItemForm, SearchItems
from market import db
from flask_login import login_user, logout_user, login_required, current_user

@app.route('/')
@app.route('/home')
def home_page():
    search_form = SearchItems()
    return render_template('home.html', search_form=search_form)

@app.route('/market', methods=['GET', 'POST'])
def market_page():
    cart_form = CartItemForm()
    selling_form = SellItemForm()
    search_form = SearchItems()
    if request.method == "POST":
        #Cart Item Logic
        if not current_user.is_authenticated:
            flash("Please log in to add items to your cart.", "warning")
            return redirect(url_for('login_page'))
        else:
            cart_item = request.form.get('cart_item')
            c_item_object = Item.query.filter_by(name=cart_item).first()
            if c_item_object:
                if c_item_object.item_in_stock(c_item_object):
                    Cart.add_to_cart(current_user, c_item_object)
                    flash(f"Added to Cart", category="success")


            return redirect(url_for('market_page'))

    if request.method == "GET":
        items = Item.query.all()
        return render_template('market.html', items=items, search_form=search_form, cart_form=cart_form, selling_form=selling_form)

@app.route('/register', methods=['GET', 'POST'])
def register_page():
    form = RegisterForm()
    search_form=SearchItems()
    if form.validate_on_submit():
        user_to_create = User(username=form.username.data,
                              email_address=form.email_address.data,
                              password=form.password1.data)
        db.session.add(user_to_create)
        db.session.commit()
        login_user(user_to_create)
        flash(f"Account created successfully! You are now logged in as {user_to_create.username}", category='success')
        return redirect(url_for('market_page'))
    if form.errors != {}: #If there are not errors from the validations
        for err_msg in form.errors.values():
            flash(f'There was an error with creating a user: {err_msg}', category='danger')

    return render_template('register.html',search_form=search_form, form=form)

@app.route('/login', methods=['GET', 'POST'])
def login_page():
    form = LoginForm()
    search_form = SearchItems()
    if form.validate_on_submit():
        attempted_user = User.query.filter_by(username=form.username.data).first()
        if attempted_user and attempted_user.check_password_correction(
                attempted_password=form.password.data
        ):
            login_user(attempted_user)
            flash(f'Success! You are logged in as: {attempted_user.username}', category='success')
            return redirect(url_for('market_page'))
        else:
            flash('Username and password are not match! Please try again', category='danger')

    return render_template('login.html',search_form=search_form, form=form)

@app.route('/logout')
def logout_page():
    logout_user()
    flash("You have been logged out!", category='info')
    return redirect(url_for("home_page"))


@app.route('/cart', methods=['GET', 'POST'])
def cart_page():
    search_form = SearchItems()
    cart_entries = Cart.query.filter_by(user_id=current_user.id)
    total = 0
    for cart_entry in cart_entries:
        total = total + (cart_entry.quantity*cart_entry.item.price)
    return render_template('cart.html',search_form=search_form, owned_items=cart_entries, total=total)


@app.route('/cart/add', methods=['POST'])
def add_quantity():
    item_id = request.form.get('item_id')
    if item_id:
        r_item = Item.query.get(item_id)
        if r_item:
            Cart.add_to_cart(current_user, r_item)
    return redirect(url_for('cart_page'))

@app.route('/cart/remove', methods=['POST'])
def remove_quantity():
    item_id = request.form.get('item_id')
    if item_id:
        r_item = Item.query.get(item_id)
        if r_item:
            Cart.remove_from_cart(current_user, r_item)
    return redirect(url_for('cart_page'))

@app.route('/search', methods=['POST'])
def search_item():
    search_form = SearchItems()
    cart_form = CartItemForm()
    if search_form.validate_on_submit():
        search_word = search_form.search_word.data.strip()

        # Perform a case-insensitive search in product name or description
        items = Item.query.filter(
            (Item.name.ilike(f"%{search_word}%")) |
            (Item.description.ilike(f"%{search_word}%"))
        ).all()

        return render_template('search_results.html', cart_form = cart_form, search_form=search_form ,items=items, query=search_word)

    # If form not valid or no input, go back to market page
    return redirect(url_for('market_page'))

