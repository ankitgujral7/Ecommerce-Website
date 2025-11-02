from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_login import LoginManager
from flask_migrate import Migrate
import os
import razorpay


# --- Flask setup ---   
app = Flask(__name__)
# Load Razorpay credentials (use defaults for local testing)
app.config['RAZORPAY_KEY_ID'] = os.getenv('RAZORPAY_KEY_ID', 'rzp_test_Rap2NSF3QxzPpk')
app.config['RAZORPAY_KEY_SECRET'] = os.getenv('RAZORPAY_KEY_SECRET', 'oOn0uTms1ed8cJ3dcMVspIi5')

# Initialize Razorpay client
razorpay_client = razorpay.Client(auth=(
    app.config['RAZORPAY_KEY_ID'],
    app.config['RAZORPAY_KEY_SECRET']
))

app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv(
    'DATABASE_URL', 'sqlite:///market.db'
)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'db9d6440093b53e60d7f9b1b')
# --- Extensions ---
db = SQLAlchemy(app)
migrate = Migrate(app, db)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = "login_page"
login_manager.login_message_category = "info"

# --- Import routes and models ---
from market import routes
from market.models import Item, User

# --- Import admin setup ---
from market import admin
