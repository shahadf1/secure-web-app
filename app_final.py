from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
import secrets

app = Flask(__name__)

#  Security Config
app.secret_key = secrets.token_hex(16)
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SECURE'] = True  # Enforced via HTTPS
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)

# Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)

class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))

# Routes

@app.route('/')
def home():
    return redirect(url_for('login'))
    
# Using bcrypt and parameterized 
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        raw_password = request.form['password']
        password = bcrypt.generate_password_hash(raw_password).decode('utf-8')
        is_admin = True if username == 'admin' else False
        new_user = User(username=username, password=password, is_admin=is_admin)
        db.session.add(new_user)
        db.session.commit()
        return redirect(url_for('login'))
    return render_template('register.html')
    
# Using bcrypt and parameterized 
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        raw_password = request.form['password']
        user = User.query.filter_by(username=username).first()
        if user and bcrypt.check_password_hash(user.password, raw_password):
            session['user_id'] = user.id
            return redirect(url_for('dashboard'))
        return 'Invalid credentials'
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    comments = Comment.query.order_by(Comment.id.desc()).all()
    return render_template('dashboard.html', user=user, comments=comments)

@app.route('/comment', methods=['POST'])
def comment():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    content = request.form['content']
    new_comment = Comment(content=content, user_id=session['user_id'])
    db.session.add(new_comment)
    db.session.commit()
    return redirect(url_for('dashboard'))

@app.route('/admin')
def admin():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    if not user.is_admin:
        return "<h1>403 Forbidden</h1><p>You do not have access to this page.</p>"
    return "<h1>Admin Panel</h1><p>Welcome, admin!</p>"

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# Run over HTTPS the secure connection
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            default_admin_pw = bcrypt.generate_password_hash('admin123').decode('utf-8')
            db.session.add(User(username='admin', password=default_admin_pw, is_admin=True))
            db.session.commit()
            print("[DEBUG] Admin created: username='admin', password='admin123'")
    app.run(ssl_context=('cert.pem', 'key.pem'), debug=True)
