from flask import Flask, render_template, redirect, url_for, request, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.exc import IntegrityError
from config import Config
from models import User, db

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

with app.app_context():
    db.create_all()


@app.route('/')
def index():
    return render_template('index.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == "POST":
        firstname = request.form["firstname"].strip()
        lastname = request.form["lastname"].strip()
        email = request.form["email"].lower().strip()
        phone = request.form["phone"].strip()
        username = request.form["username"]
        password = request.form["password"]
        confirmpassword = request.form["confirmpassword"]
        if not firstname or not lastname or not email or not phone or not username or not password or not confirmpassword:
            flash("Inputs cannot be empty")
            return render_template("signup.html")
        if len(password) < 8:
            flash("Password must be at least 8 characters")
            return render_template("signup.html")
        if password != confirmpassword:
            flash("Passwords do not match")
            return render_template("signup.html")
        if '@'  not in email or '.' not in email.split('@')[1]:
            flash("Invalid email format")
            return render_template("signup.html")
        if (
            not any(c.islower() for c in password)
            or not any(c.isupper() for c in password)
            or not any(c.isdigit() for c in password)
            or not any(not c.isalnum() for c in password)
        ):
            flash("Password must contain at least one lowercase letter, one uppercase letter, one digit, and one special character")
            return render_template("signup.html")

        try:
            user = User(
                firstname=firstname,
                lastname=lastname,
                email=email,
                phone=phone,
                username=username,
                password_hash=generate_password_hash(password),
            )
            db.session.add(user)
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            flash("Username or email already exist")
            return render_template("signup.html")
        return redirect(url_for("login"))
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]
        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password_hash, password):
            session.clear() 
            session["user_id"] = user.id 
            session["username"] = user.username 
            return redirect(url_for("index"))



    return render_template('login.html')

@app.route('/plans')
def plans():
    return render_template('plans.html')

@app.route('/memberships')
def memberships():
    return render_template('memberships.html')

@app.route('/social')
def social():
    return render_template('social.html')

@app.route('/purchase')
def purchase():
    return render_template('purchase.html')

if __name__ == '__main__':
    app.run(debug=True)


