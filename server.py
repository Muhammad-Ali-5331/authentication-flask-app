from flask import Flask, render_template, request, url_for, redirect,send_from_directory,flash
from werkzeug.security import generate_password_hash, check_password_hash
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin, login_user, LoginManager, login_required, current_user, logout_user

app = Flask(__name__)

app.config['SECRET_KEY'] = 'any-secret-key-you-choose'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

##CREATE TABLE IN DB
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(100))
    name = db.Column(db.String(1000))

# #Line below only required once, when creating DB.
# with app.app_context():
#     db.create_all()

login_manager = LoginManager()
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

@app.route('/')
def home():
    return render_template("index.html",current_user=current_user)

@app.route('/register',methods=["GET","POST"])
def register():
    if request.method == "POST":
        existing_user = db.session.query(User).filter_by(email=request.form['email']).first()
        if not existing_user:
            new_user = User(name=request.form['name'], email=request.form['email'],password=generate_password_hash(request.form['password'], method='pbkdf2:sha256', salt_length=8))
            db.session.add(new_user)
            db.session.commit()
            login_user(new_user)
            return redirect(url_for('secrets'))
        flash("User with this email already exits. Try Loging in.")
        return redirect(url_for('login'))
    return render_template("register.html")

@app.route('/login',methods=["GET","POST"])
def login():
    if request.method == "POST":
        user = db.session.query(User).filter_by(email=request.form['email']).first()
        if user:
            if check_password_hash(user.password, request.form['password']):
                login_user(user)
                return redirect(url_for('secrets'))
            else:
                flash('Invalid Email or Password!')
                return redirect('login')
        else:
            flash("No user exist with given email. Register First.")
            return redirect(url_for('register'))
    return render_template("login.html")

@app.route('/secrets')
@login_required
def secrets():
    return render_template("secrets.html")

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))

@app.route('/download')
def download():
    return send_from_directory("./static/files","cheat_sheet.pdf")

if __name__ == "__main__":
    app.run(debug=True)