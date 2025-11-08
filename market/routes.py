from market import app, razorpay_client
from flask import render_template, redirect, url_for, flash, request, jsonify
from market.models import Item, User, Cart, UserDetails, Order, OrderItem
from market.forms import RegisterForm, LoginForm, CartItemForm, SellItemForm, SearchItems, AddressForm
from market import db, razorpay
from flask_login import login_user, logout_user, login_required, current_user
from datetime import datetime
from sqlalchemy.orm import joinedload

@app.route('/')
@app.route('/home')
def home_page():
    search_form = SearchItems()
    return render_template('home.html', search_form=search_form)

@app.route('/market', methods=['GET'])
def market_page():
    cart_form = CartItemForm()
    search_form = SearchItems()
    items = Item.query.all()
    return render_template('market.html', items=items, search_form=search_form, cart_form=cart_form)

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

@app.route('/cart/address', methods=['GET','POST'])
def save_address():
    form=AddressForm()
    search_form=SearchItems()
    if request.method=='POST' and form.validate_on_submit():
        user_address=UserDetails(user_id=current_user.id, address=form.address.data, 
                                 city=form.city.data, state=form.state.data, 
                                 pincode=form.pincode.data, phone_number=form.phone_number.data)
        db.session.add(user_address)
        db.session.commit()

    addresses = UserDetails.query.filter_by(user_id=current_user.id).all()
    return render_template('add_address.html', form=form, search_form=search_form, addresses=addresses)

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

@app.route('/search', methods=['GET','POST'])
def search_item():
    search_form = SearchItems()
    cart_form = CartItemForm()
    if request.method == 'POST' and search_form.validate_on_submit():
        search_word = search_form.search_word.data.strip()

        # Perform a case-insensitive search in product name or description
        items = Item.query.filter(
            (Item.name.ilike(f"%{search_word}%")) |
            (Item.description.ilike(f"%{search_word}%"))
        ).all()
        
        return render_template('search_results.html', cart_form = cart_form, search_form=search_form ,items=items, query=search_word)

    
    # If form not valid or no input, go back to market page
    return redirect(url_for('cart_page'))


@app.route('/add_to_cart', methods=['POST'])
@login_required
def add_cart():
    cart_item_name = request.form.get('cart_item')
    if not cart_item_name:
        flash("No item selected to add", "warning")

    item = Item.query.filter_by(name=cart_item_name).first()
    if item:
        if item.item_in_stock(item):
            Cart.add_to_cart(current_user, item)
            flash(f"Added {item.name} to cart", "success")
        else:
            flash(f"{item.name} is out of stock", "danger")
    return redirect(request.referrer or url_for('cart_page'))

@app.route('/delete_address/<int:address_id>', methods=['POST'])
@login_required
def delete_address(address_id):
    address = UserDetails.query.filter_by(id=address_id, user_id=current_user.id).first()
    if address:
        db.session.delete(address)
        db.session.commit()
        flash("Address deleted successfully!", "success")
    else:
        flash("Address not found or unauthorized!", "danger")
    return redirect(url_for('save_address'))


from datetime import datetime
from flask import jsonify, request, render_template, redirect, url_for, flash
from flask_login import login_required, current_user

@app.route('/checkout', methods=["GET", "POST"])
@login_required
def checkout_page():
    search_form = SearchItems()
    cart_items = Cart.query.filter_by(user_id=current_user.id).all()
    addresses = UserDetails.query.filter_by(user_id=current_user.id).all()

    if not addresses:
        flash("Please add a shipping address", category="warning")
        return redirect(url_for('save_address'))

    # Calculate total
    total_price = sum(cart_item.quantity * cart_item.item.price for cart_item in cart_items)
    amount_in_paise = int(total_price * 100)

    # Create Razorpay order
    razorpay_order = razorpay_client.order.create({
        "amount": amount_in_paise,
        "currency": "INR",
        "payment_capture": "1"
    })

    # Create pending order entry
    new_order = Order(
        user_id=current_user.id,
        total_amount=total_price,
        razorpay_order_id=razorpay_order['id'],
        status="Pending",
        created_at=datetime.utcnow()
    )
    db.session.add(new_order)
    db.session.commit()

    # ✅ Fixed variable typo (was razorpay_orderrazorpay_order_id)
    return render_template(
        "checkout.html",
        search_form=search_form,
        cart_items=cart_items,
        addresses=addresses,
        total=total_price,
        razorpay_order_id=razorpay_order['id'],
        razorpay_key_id=app.config['RAZORPAY_KEY_ID']
    )


@app.route("/payment/success", methods=["POST"])
@login_required
def payment_success():
    data = request.get_json()
    print("Payment data:", data)

    # Safely extract values
    razorpay_order_id = data.get('razorpay_order_id')
    razorpay_payment_id = data.get('razorpay_payment_id')
    razorpay_signature = data.get('razorpay_signature')
    address_id = data.get('address_id')

    if not razorpay_payment_id:
        return jsonify({"status": "error", "message": "Missing payment ID"}), 400

    # ✅ Find the order by Razorpay order ID
    order = Order.query.filter_by(razorpay_order_id=razorpay_order_id, user_id=current_user.id).first()
    if not order:
        print("No matching order found for:", razorpay_order_id)
        return jsonify({"status": "error", "message": "Order not found"}), 404

    # ✅ Mark order as paid
    order.razorpay_payment_id = razorpay_payment_id
    order.razorpay_signature = razorpay_signature
    order.status = "Paid"
    order.address_id = address_id

    # ✅ Move items from Cart → OrderedItems
    cart_items = Cart.query.filter_by(user_id=current_user.id).all()
    for cart_item in cart_items:
        ordered_item = OrderItem(
            order_id=order.id,                 # ✅ use order.id (integer)
            item_id=cart_item.item.id,         # ✅ use item_id not item
            quantity=cart_item.quantity,
            price=cart_item.item.price
        )
        db.session.add(ordered_item)

        item = Item.query.get(cart_item.item.id)
        if item.stock >= cart_item.quantity:
            item.stock -= cart_item.quantity
        else:
            item.stock = 0  # Safety fallback

    # ✅ Empty the cart
    for cart_item in cart_items:
        db.session.delete(cart_item)

    db.session.commit()

    return jsonify({"status": "success"})

@app.route('/my_orders')
@login_required
def my_orders():
    search_form = SearchItems()
    orders = (
        Order.query
        .filter_by(user_id=current_user.id)
        .options(joinedload(Order.order_items).joinedload(OrderItem.item))
        .order_by(Order.created_at.desc())
        .all()
    )
    return render_template("my_orders.html", orders=orders, search_form=search_form)

@app.route("/order/success")
@login_required
def order_success():
    search_form = SearchItems()
    return render_template("order_success.html", search_form=search_form)


@app.route('/admin/mark_delivered/<int:order_id>', methods=['POST'])
@login_required
def mark_delivered(order_id):
    if not current_user.is_authenticated or current_user.username != "admin":
        flash("Access denied.", "danger")
        return redirect(url_for('login_page'))
    
    order = Order.query.get_or_404(order_id)
    order.status = 'Delivered'
    db.session.commit()
    flash(f"✅ Order #{order.id} marked as Delivered!", "success")
    return redirect(request.referrer or url_for('orders.index'))