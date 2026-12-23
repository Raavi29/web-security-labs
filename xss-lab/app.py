"""
xss-lab — an INTENTIONALLY VULNERABLE Flask app for learning, on localhost only.

It is deliberately insecure so you can practise the Ethical Hacking tasks
(reflected XSS, stored XSS, CSRF, LFI) against something real. NEVER deploy this
or expose it beyond 127.0.0.1. It is a teaching target, the same idea as DVWA.

Run:  pip install -r requirements.txt  &&  python app.py
Open: http://127.0.0.1:5000
"""
from flask import Flask, request, render_template, make_response, redirect, url_for
import os

app = Flask(__name__)

# In-memory "database". No real users, no real data.
COMMENTS = []                      # stored XSS target
PROFILE = {"email": "student@lab.local"}   # CSRF target
PAGES_DIR = os.path.join(os.path.dirname(__file__), "pages")


@app.route("/")
def home():
    return render_template("home.html")


# --- Task 20: Reflected XSS ---------------------------------------------------
# VULNERABLE: the query is echoed into the page without escaping (|safe).
@app.route("/search")
def search():
    q = request.args.get("q", "")
    return render_template("search.html", q=q)


# --- Task 20: Stored XSS ------------------------------------------------------
# VULNERABLE: comments are stored and rendered raw.
@app.route("/comments", methods=["GET", "POST"])
def comments():
    if request.method == "POST":
        COMMENTS.append(request.form.get("comment", ""))
        return redirect(url_for("comments"))
    return render_template("comments.html", comments=COMMENTS)


# --- Task 22: CSRF ------------------------------------------------------------
# VULNERABLE: change-email accepts a POST with no anti-CSRF token, so a hidden
# form on another page can submit it while you are logged in.
@app.route("/profile", methods=["GET", "POST"])
def profile():
    if request.method == "POST":
        PROFILE["email"] = request.form.get("email", PROFILE["email"])
        return redirect(url_for("profile"))
    return render_template("profile.html", email=PROFILE["email"])


# --- Task 21: LFI -------------------------------------------------------------
# VULNERABLE: builds a file path straight from user input (path traversal).
@app.route("/page")
def page():
    name = request.args.get("name", "welcome")
    path = os.path.join(PAGES_DIR, name)   # no sanitisation -> ../../ works
    try:
        with open(path) as fh:
            body = fh.read()
    except Exception as exc:
        body = f"Could not read page: {exc}"
    return render_template("page.html", name=name, body=body)


if __name__ == "__main__":
    os.makedirs(PAGES_DIR, exist_ok=True)
    with open(os.path.join(PAGES_DIR, "welcome"), "w") as fh:
        fh.write("Welcome to the xss-lab pages feature.")
    # host is pinned to localhost on purpose.
    app.run(host="127.0.0.1", port=5000, debug=True)
