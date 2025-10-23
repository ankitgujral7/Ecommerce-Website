from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_login import LoginManager
from flask_migrate import Migrate
import os

# --- Flask setup ---
app = Flask(__name__)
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
