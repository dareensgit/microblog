import os
import sentry_sdk
from sentry_sdk.integrations.flask import FlaskIntegration
from flask import Flask, request, g, session, redirect, render_template_string
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import IntegrityError

sentry_sdk.init(
    dsn=os.environ.get("SENTRY_DSN"),
    integrations=[FlaskIntegration()],
    traces_sample_rate=1.0,
    environment="lab",
    release="v1.0-lab10",
)

app = Flask(__name__)
app.config["SECRET_KEY"] = "dev-only"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///blog.db"
db = SQLAlchemy(app)


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(50), nullable=False)


class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), unique=True, nullable=False)
    body = db.Column(db.Text, nullable=False)


class CustomAppError(Exception):
    pass


with app.app_context():
    db.create_all()

PAGE = (
    "<h1>Microblog</h1><p>User: {{ user }}</p>"
    "<h3>Register</h3><form method='post' action='/register'>"
    "<input name='username'><input name='password'><button>Register</button></form>"
    "<h3>Login</h3><form method='post' action='/login'>"
    "<input name='username'><input name='password'><button>Login</button></form>"
    "<h3>New post</h3><form method='post' action='/post'>"
    "<input name='title'><input name='body'><button>Post</button></form>"
    "<h3>Posts</h3>{% for p in posts %}<p><b>{{ p.title }}</b>: {{ p.body }}</p>{% endfor %}"
)


@app.before_request
def before_request():
    g.user = session.get("user", "anonymous")
    sentry_sdk.set_user({"id": g.user})
    sentry_sdk.set_tag("version", "v1.0-lab10")
    sentry_sdk.set_tag("environment", "lab")
    sentry_sdk.add_breadcrumb(
        category="navigation", message=f"Accessing {request.path}", level="info"
    )


@app.route("/")
def index():
    return render_template_string(PAGE, user=g.user, posts=Post.query.all())


@app.route("/sentry-debug")
def trigger_error():
    division_by_zero = 1 / 0


@app.route("/register", methods=["POST"])
def register():
    username = request.form.get("username")
    password = request.form.get("password")
    if not username or not password:
        sentry_sdk.set_tag("event_type", "missing_fields")
        sentry_sdk.capture_message("Register attempt with missing fields", level="warning")
        return "Missing fields", 400
    try:
        db.session.add(User(username=username, password=password))
        db.session.commit()
    except IntegrityError as e:
        db.session.rollback()
        sentry_sdk.capture_exception(e)
        return "Username taken", 409
    return redirect("/")


@app.route("/login", methods=["POST"])
def login():
    username = request.form.get("username")
    password = request.form.get("password")
    user = User.query.filter_by(username=username, password=password).first()
    if not user:
        sentry_sdk.set_tag("event_type", "invalid_login")
        sentry_sdk.capture_message(
            "Custom event: user attempted invalid login", level="warning"
        )
        return "Invalid login", 401
    session["user"] = username
    return redirect("/")


@app.route("/post", methods=["POST"])
def create_post():
    sentry_sdk.add_breadcrumb(category="db", message="Saving new post", level="info")
    try:
        db.session.add(Post(title=request.form.get("title"), body=request.form.get("body")))
        db.session.commit()
    except IntegrityError as e:
        db.session.rollback()
        sentry_sdk.capture_exception(e)
        return "Conflict or invalid data", 409
    return redirect("/")


@app.route("/user/<int:user_id>")
def profile(user_id):
    sentry_sdk.add_breadcrumb(category="db", message=f"Looking up user {user_id}", level="info")
    user = db.session.get(User, user_id)
    if user is None:
        return "User not found", 404
    return f"Profile of {user.username}"


@app.route("/search")
def search():
    try:
        page = int(request.args.get("page", ""))
    except ValueError:
        return "Invalid page number", 400
    if page > 1000:
        sentry_sdk.set_tag("event_type", "suspicious_param")
        sentry_sdk.capture_message("Custom event: suspicious page parameter", level="warning")
    return f"Page {page}"


@app.route("/custom-error")
def custom_error():
    raise CustomAppError("Custom failure: invalid resource requested")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)