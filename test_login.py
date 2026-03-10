from shield import create_app
from models import db, User, bcrypt
from flask import session

app = create_app()
with app.app_context():
    try:
        username = 'admin'
        password = 'admin123'
        print(f"Checking user: {username}")
        user = User.query.filter_by(username=username).first()
        if user:
            print(f"User found: {user.username}")
            is_valid = bcrypt.check_password_hash(user.password, password)
            print(f"Password valid: {is_valid}")
        else:
            print("User NOT found")
    except Exception as e:
        import traceback
        traceback.print_exc()
