from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text

app = Flask(__name__)
app.secret_key = 'supersecretkey'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# User model
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)

@app.route('/')
def home():
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        new_user = User(username=username, password=password)
        db.session.add(new_user)
        db.session.commit()
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        # VULNERABLE SQL (for demonstration purposes) these are not parameterized going directly to the DB
        query = text(f"SELECT * FROM user WHERE username = '{username}' AND password = '{password}'")
        result = db.session.execute(query)
        user = result.fetchone()

        if user:
            session['user_id'] = user[0]  # user[0] = id
            return redirect(url_for('dashboard'))
        return 'Invalid credentials'

        # SECURE VERSION (We will this after demonstrating vulnerability)
        # user = User.query.filter_by(username=username, password=password).first()
        # if user:
        #     session['user_id'] = user.id
        #     return redirect(url_for('dashboard'))
        # return 'Invalid credentials'

    return render_template('login.html')

#@app.route('/dashboard')
#def dashboard():
    #if 'user_id' not in session:
        #return redirect(url_for('login'))
    #user = User.query.get(session['user_id'])
    #return f"<h2>Welcome, {user.username}!</h2><p>This is your dashboard.</p>"


@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    comments = Comment.query.order_by(Comment.id.desc()).all()
    return render_template('dashboard.html', user=user, comments=comments)



class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))

@app.route('/comment', methods=['POST'])
def comment():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    content = request.form['content']
    new_comment = Comment(content=content, user_id=session['user_id'])
    db.session.add(new_comment)
    db.session.commit()
    return redirect(url_for('dashboard'))



@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
