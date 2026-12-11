from flask import Flask, abort, render_template, redirect, url_for, request, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.exc import IntegrityError
from config import Config
from models import Memberships, User, WorkoutDay, WorkoutPlan, db

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

with app.app_context():
    db.create_all()

MEMBERSHIP_PLANS = {
    "guides": "Guides Membership",
    "workout": "Workout Membership",
    "ultimate": "Ultimate Membership",
}


def has_membership(user_id, *categories):
    return Memberships.query.filter(
        Memberships.user_id == user_id,
        Memberships.is_paid.is_(True),
        Memberships.category.in_(categories),
    ).first() is not None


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

        flash("Invalid username or password.")

    return render_template('login.html')

@app.route('/plans', methods=['GET', 'POST'])
def plans():
    user_id = session.get("user_id")
    if user_id is None or db.session.get(User, user_id) is None:
        session.clear()
        flash("Please log in to create and view workout plans.")
        return redirect(url_for("login"))

    weekdays = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
    workouts = {"running", "weights", "yoga"}
    plan = WorkoutPlan.query.filter_by(user_id=user_id).order_by(WorkoutPlan.id.desc()).first()

    if request.method == "POST":
        if not has_membership(user_id, "workout", "ultimate"):
            flash("A Workout or Ultimate membership is required to save a plan.")
            return redirect(url_for("memberships"))

        name = request.form.get("name", "").strip()
        if not name or len(name) > 100:
            flash("Enter a plan name between 1 and 100 characters.")
            return redirect(url_for("plans"))

        selected_days = []
        for day in weekdays:
            workout = request.form.get(f"workout_{day.lower()}", "")
            if workout and workout not in workouts:
                flash("Choose a valid workout for each selected day.")
                return redirect(url_for("plans"))
            if workout:
                selected_days.append(WorkoutDay(day=day, workout=workout))

        if not selected_days:
            flash("Choose at least one workout before saving your plan.")
            return redirect(url_for("plans"))

        if plan is None:
            plan = WorkoutPlan(name=name, user_id=user_id)
        else:
            plan.name = name
            plan.days.clear()
        plan.days.extend(selected_days)
        db.session.add(plan)
        db.session.commit()
        flash("Your plan has been saved.")
        return redirect(url_for("plans"))

    selected_workouts = {day.day.lower(): day.workout for day in plan.days} if plan else {}
    return render_template(
        "plans.html",
        plan=plan,
        selected_workouts=selected_workouts,
        can_save_plan=has_membership(user_id, "workout", "ultimate"),
    )

@app.route('/memberships')
def memberships():
    return render_template('memberships.html')

@app.route('/memberships/purchase/<category>', methods=['POST'])
def purchase_membership(category):
    user_id = session.get("user_id")
    user = db.session.get(User, user_id) if user_id is not None else None
    if user is None:
        session.clear()
        flash("Please log in before activating a membership.")
        return redirect(url_for("login"))

    title = MEMBERSHIP_PLANS.get(category)
    if title is None:
        abort(404)

    membership = Memberships.query.filter_by(
        user_id=user_id,
        category=category,
    ).first()
    if membership is None:
        membership = Memberships(
            user_id=user_id,
            category=category,
            title=title,
            is_paid=True,
        )
    else:
        membership.title = title
        membership.is_paid = True

    db.session.add(membership)
    db.session.commit()
    flash(f"{title} purchased.")
    return redirect(url_for("memberships"))

@app.route('/social')
def social():
    return render_template('social.html')

@app.route('/guides')
def guides():
    user_id = session.get("user_id")
    can_view_paid_guides = user_id is not None and has_membership(
        user_id, "guides", "ultimate"
    )
    return render_template(
        'guides.html',
        can_view_paid_guides=can_view_paid_guides,
    )

@app.route('/test')
def test():
    return render_template('test.html')

@app.route('/runningadvice')
def runningadvice():
    return render_template('runningadvice.html')

@app.route('/weightsadvice')
def weightsadvice():
    user_id = session.get("user_id")
    user = db.session.get(User, user_id) if user_id is not None else None
    if user is None:
        session.clear()
        flash("Please log in to view this guide.")
        return redirect(url_for("login"))
    if not has_membership(user_id, "guides", "ultimate"):
        flash("A Guides or Ultimate membership is required to view this guide.")
        return redirect(url_for("memberships"))
    return render_template('weightsadvice.html')

@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("You have been logged out.")
    return redirect(url_for("login"))

if __name__ == '__main__':
    app.run(debug=True)


