"""The shop. Both builds run this same file.

`guard.<name>` is the breakable or the fixed version of one weakness, chosen
once when the app starts. Nothing else here depends on the build.
"""

import secrets
import sqlite3
import time
from pathlib import Path
from types import SimpleNamespace

from flask import Flask, abort, flash, g, redirect, render_template, request, session, url_for

from . import db as database
from .weaknesses import ALL

BUILDS = ("breakable", "fixed")
GUIDES = Path(__file__).parent / "guides"


def create_app(build, instance, payment_pause=0.05):
    if build not in BUILDS:
        raise ValueError(f"build must be one of {BUILDS}")
    instance = Path(instance)
    instance.mkdir(parents=True, exist_ok=True)
    guard = SimpleNamespace(**{w.module: getattr(w.load(), build) for w in ALL})

    app = Flask(__name__)
    app.config.update(
        BUILD=build,
        DATABASE=str(instance / f"{build}.db"),
        SECRET_KEY=guard.session_key(instance),
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_NAME=f"glasshouse_{build}",  # so both can be open at once
        MAX_CONTENT_LENGTH=64 * 1024,
    )
    database.create(app.config["DATABASE"], guard.password_storage.hash)

    # --- plumbing ---------------------------------------------------------

    def db():
        if "db" not in g:
            g.db = database.connect(app.config["DATABASE"])
        return g.db

    @app.teardown_appcontext
    def close(_error):
        if "db" in g:
            g.pop("db").close()

    @app.before_request
    def before():
        session.setdefault("csrf", secrets.token_urlsafe(24))
        g.user = None
        if "user_id" in session:
            g.user = db().execute(
                "SELECT * FROM users WHERE id = ?", (session["user_id"],)).fetchone()
        if request.method == "POST" and not guard.csrf(request.form, session):
            abort(403, "This form did not come from the shop. Reload the page and try again.")

    @app.context_processor
    def shared():
        basket = session.get("basket", [])
        return {
            "build": build, "user": g.get("user"), "csrf_token": session.get("csrf", ""),
            "basket_count": len(basket),
        }

    @app.template_filter("rupees")
    def rupees(amount):
        return f"{'-' if amount < 0 else ''}₹{abs(amount):,}"

    def need_login():
        if g.user is None:
            return redirect(url_for("login", next=request.path))

    @app.errorhandler(403)
    @app.errorhandler(404)
    @app.errorhandler(429)
    def problem(error):
        return render_template("problem.html", error=error), error.code

    # --- looking around ---------------------------------------------------

    @app.get("/")
    def home():
        text = request.args.get("q", "")
        try:
            products = guard.sql_injection(db(), text)
        except sqlite3.Error as error:
            return render_template("problem.html", error=SimpleNamespace(
                code=500, name="Search failed", description=str(error))), 500
        return render_template(
            "home.html", products=products, text=text, shown=guard.reflected_xss(text))

    @app.get("/plants/<int:product_id>")
    def product(product_id):
        item = db().execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
        if item is None:
            abort(404, "We do not sell that plant.")
        reviews = db().execute(
            "SELECT * FROM reviews WHERE product_id = ? ORDER BY id", (product_id,)).fetchall()
        reviews = [{"author": r["author"], "body": guard.stored_xss(r["body"])} for r in reviews]
        return render_template("product.html", item=item, reviews=reviews)

    @app.post("/plants/<int:product_id>/reviews")
    def review(product_id):
        if (stop := need_login()) is not None:
            return stop
        body = request.form.get("body", "").strip()
        if body:
            db().execute("INSERT INTO reviews (product_id, author, body) VALUES (?,?,?)",
                         (product_id, g.user["name"], body))
            db().commit()
        return redirect(url_for("product", product_id=product_id))

    @app.get("/guides")
    def guides():
        name = request.args.get("name", "watering.txt")
        text = guard.path_traversal(GUIDES, name)
        if text is None:
            abort(404, "There is no guide with that name.")
        names = sorted(p.name for p in GUIDES.glob("*.txt"))
        return render_template("guides.html", names=names, name=name, text=text)

    # --- buying -----------------------------------------------------------

    @app.post("/basket")
    def add_to_basket():
        item = db().execute("SELECT * FROM products WHERE id = ?",
                            (request.form.get("product_id", type=int),)).fetchone()
        if item is None:
            abort(404, "We do not sell that plant.")
        try:
            quantity = guard.negative_quantity(request.form.get("quantity", "1"))
        except ValueError as error:
            flash(str(error) if "Choose" in str(error) else "Enter a whole number.")
            return redirect(url_for("product", product_id=item["id"]))
        line = {"product_id": item["id"], "name": item["name"], "quantity": quantity,
                "price": guard.client_price(request.form, item)}
        session["basket"] = [*session.get("basket", []), line]
        return redirect(url_for("basket"))

    @app.get("/basket")
    def basket():
        lines = session.get("basket", [])
        total = sum(line["quantity"] * line["price"] for line in lines)
        return render_template("basket.html", lines=lines, total=total)

    @app.post("/basket/empty")
    def empty_basket():
        session.pop("basket", None)
        return redirect(url_for("basket"))

    @app.post("/checkout")
    def checkout():
        if (stop := need_login()) is not None:
            return stop
        lines = session.get("basket", [])
        if not lines:
            return redirect(url_for("basket"))
        total = sum(line["quantity"] * line["price"] for line in lines)
        codes = [c.strip().upper() for c in request.form.get("coupons", "").split(",") if c.strip()]
        total = guard.coupon_stacking(db(), codes, total)
        card = request.form.get("gift_card", "").strip().upper()
        if card and not guard.gift_card_race(db(), card, total, payment_pause):
            flash("That gift card does not cover this order.")
            return redirect(url_for("basket"))
        summary = ", ".join(f"{line['quantity']} x {line['name']}" for line in lines)
        order_id = db().execute(
            "INSERT INTO orders (user_id, summary, total, address) VALUES (?,?,?,?)",
            (g.user["id"], summary, total, request.form.get("address", ""))).lastrowid
        db().commit()
        session.pop("basket", None)
        return redirect(url_for("order", order_id=order_id))

    @app.get("/orders/<int:order_id>")
    def order(order_id):
        if (stop := need_login()) is not None:
            return stop
        found = guard.order_idor(db(), order_id, g.user)
        if found is None:
            abort(404, "You have no order with that number.")
        return render_template("order.html", order=found)

    # --- accounts ---------------------------------------------------------

    def start_session(user_id):
        # A new session at every login, so an old cookie cannot be reused.
        basket = session.get("basket")
        session.clear()
        session.update(user_id=user_id, csrf=secrets.token_urlsafe(24))
        if basket:
            session["basket"] = basket

    @app.route("/signup", methods=["GET", "POST"])
    def signup():
        if request.method == "POST":
            person = guard.mass_assignment(request.form.to_dict())
            if not all(person.get(k, "").strip() for k in ("name", "email", "password")):
                flash("Fill in your name, email and a password.")
                return redirect(url_for("signup"))
            try:
                user_id = db().execute(
                    "INSERT INTO users (name, email, password, role) VALUES (?,?,?,?)",
                    (person["name"], person["email"].lower(),
                     guard.password_storage.hash(person["password"]), person["role"])).lastrowid
                db().commit()
            except sqlite3.IntegrityError:
                flash("That email already has an account. Log in instead.")
                return redirect(url_for("login"))
            start_session(user_id)
            return redirect(url_for("account"))
        return render_template("signup.html")

    @app.route("/login", methods=["GET", "POST"])
    def login():
        target = request.values.get("next", "")
        if request.method == "POST":
            email = request.form.get("email", "").lower()
            if not guard.login_guessing(db(), email, request.remote_addr):
                abort(429, "Too many wrong passwords. Try again in 15 minutes.")
            user = db().execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
            if user and guard.password_storage.check(
                    user["password"], request.form.get("password", "")):
                start_session(user["id"])
                return redirect(guard.open_redirect(target))
            db().execute("INSERT INTO failed_logins VALUES (?,?,?)",
                         (email, request.remote_addr, time.time()))
            db().commit()
            flash("That email and password do not match.")
        return render_template("login.html", target=target)

    @app.post("/logout")
    def logout():
        session.clear()
        return redirect(url_for("home"))

    @app.get("/account")
    def account():
        if (stop := need_login()) is not None:
            return stop
        orders = db().execute(
            "SELECT * FROM orders WHERE user_id = ? ORDER BY id DESC", (g.user["id"],)).fetchall()
        return render_template("account.html", orders=orders)

    @app.post("/account/email")
    def change_email():
        if (stop := need_login()) is not None:
            return stop
        try:
            db().execute("UPDATE users SET email = ? WHERE id = ?",
                         (request.form.get("email", "").lower(), g.user["id"]))
            db().commit()
        except sqlite3.IntegrityError:
            flash("Another account uses that email.")
        return redirect(url_for("account"))

    @app.get("/admin")
    def admin():
        if not guard.missing_role_check(g.user):
            abort(404)
        people = db().execute("SELECT id, name, email, role FROM users ORDER BY id").fetchall()
        orders = db().execute("SELECT * FROM orders ORDER BY id").fetchall()
        return render_template("admin.html", people=people, orders=orders)

    return app
