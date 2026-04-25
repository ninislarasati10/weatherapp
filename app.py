from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy
import requests, random

app = Flask(__name__)
app.secret_key = "secret123"

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(100))
    nickname = db.Column(db.String(100), unique=True)
    score = db.Column(db.Integer, default=0)

questions = [
    {
        "q": "Apa fungsi dari print() di Python?",
        "options": ["Menampilkan output", "Menghapus data", "Menyimpan file", "Menghentikan program"],
        "answer": "Menampilkan output"
    },
    {
        "q": "Tipe data untuk angka desimal di Python adalah?",
        "options": ["int", "float", "str", "bool"],
        "answer": "float"
    },
    {
        "q": "Apa kegunaan dari loop for?",
        "options": ["Mengulang kode", "Menyimpan data", "Menghapus variabel", "Menampilkan error"],
        "answer": "Mengulang kode"
    },
    {
        "q": "Library Python yang sering digunakan untuk Machine Learning?",
        "options": ["TensorFlow", "HTML", "CSS", "Photoshop"],
        "answer": "TensorFlow"
    },
    {
        "q": "Simbol untuk membuat komentar di Python adalah?",
        "options": ["#", "//", "<!-- -->", "**"],
        "answer": "#"
    }
]

@app.route("/", methods=["GET","POST"])
def home():
    weather=None
    if request.method=="POST":
        url="https://api.open-meteo.com/v1/forecast?latitude=0&longitude=0&daily=temperature_2m_max,temperature_2m_min&timezone=auto"
        res=requests.get(url).json()
        weather=res['daily']
    return render_template("home.html", weather=weather)

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method=="POST":
        username=request.form["username"]
        password=request.form["password"]
        nickname=request.form["nickname"]
        if User.query.filter_by(username=username).first():
            return "Username sudah dipakai"
        user=User(username=username,password=password,nickname=nickname)
        db.session.add(user)
        db.session.commit()
        return redirect("/login")
    return render_template("register.html")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method=="POST":
        user=User.query.filter_by(username=request.form["username"],password=request.form["password"]).first()
        if user:
            session["user"]=user.id
            return redirect("/quiz")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.pop("user",None)
    return redirect("/")

@app.route("/quiz", methods=["GET","POST"])
def quiz():
    if "user" not in session:
        return redirect("/login")
    question=random.choice(questions)
    if request.method=="POST":
        if request.form["answer"]==request.form["correct"]:
            user=User.query.get(session["user"])
            user.score+=10
            db.session.commit()
    user=User.query.get(session["user"])
    return render_template("quiz.html", q=question, score=user.score)

@app.route("/leaderboard")
def leaderboard():
    users=User.query.order_by(User.score.desc()).all()
    return render_template("leaderboard.html", users=users)

if __name__=="__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
