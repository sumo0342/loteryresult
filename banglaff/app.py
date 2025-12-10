from flask import Flask, render_template, request, redirect, session, jsonify
from datetime import date
from database import (
    init_db, load_data, update_market,
    save_history, get_history, get_admin, update_admin
)

app = Flask(__name__)
app.secret_key = "CHANGE_ME"

# Initialize Database
init_db()

last_reset_day = ""


# ------------------------------------
# Daily Reset Automatically
# ------------------------------------
@app.before_request
def auto_reset():
    global last_reset_day
    today = date.today().isoformat()

    if last_reset_day != today:
        save_history()  # Move current data to old records
        last_reset_day = today


# ------------------------------------
# Public Pages
# ------------------------------------
@app.route("/")
def front_page():
    data = load_data()
    return render_template("index.html", data=data)


@app.route("/get-data")
def get_data():
    return jsonify(load_data())


@app.route("/old-records")
def old_page():
    history = get_history()
    return render_template("old_records.html", history=history)


# ------------------------------------
# Admin Login Routes
# ------------------------------------
@app.route("/admin-login", methods=["GET", "POST"])
def admin_login():
    creds = get_admin()
    error = None

    if request.method == "POST":
        entered_user = request.form.get("username")
        entered_pass = request.form.get("password")

        if entered_user == creds[0] and entered_pass == creds[1]:
            session["admin"] = True
            return redirect("/admin/dashboard")

        error = "Invalid username or password"

    return render_template("admin_login.html", error=error)


@app.route("/admin/logout")
def logout():
    session.clear()
    return redirect("/admin-login")


# ------------------------------------
# Admin Dashboard
# ------------------------------------
@app.route("/admin/dashboard")
def dashboard():
    if not session.get("admin"):
        return redirect("/admin-login")

    data = load_data()
    return render_template("admin_dashboard.html", data=data)


# ------------------------------------
# Updating Sections
# ------------------------------------
@app.route("/admin/update/bangla_ff", methods=["POST"])
def update_bangla_ff():
    if not session.get("admin"):
        return redirect("/admin-login")

    update_market("bangla_ff", {
        "r2": request.form.get("r2", "").split(","),
        "r3": request.form.get("r3", "").split(",")
    })
    return redirect("/admin/dashboard")


@app.route("/admin/update/ff_kolkata", methods=["POST"])
def update_ff_kolkata():
    if not session.get("admin"):
        return redirect("/admin-login")

    update_market("ff_kolkata", {
        "r2": request.form.get("r2", "").split(","),
        "r3": request.form.get("r3", "").split(",")
    })
    return redirect("/admin/dashboard")


@app.route("/admin/update/main_bazar", methods=["POST"])
def update_main_bazar():
    if not session.get("admin"):
        return redirect("/admin-login")

    update_market("main_bazar", {
        "market": request.form.get("market"),
        "open": request.form.get("open"),
        "close": request.form.get("close"),
        "r1": request.form.get("r1", "").split(","),
        "r2": request.form.get("r2", "").split(",")
    })
    return redirect("/admin/dashboard")


@app.route("/admin/update/pk_mumbai", methods=["POST"])
def update_pk_mumbai():
    if not session.get("admin"):
        return redirect("/admin-login")

    update_market("pk_mumbai", {
        "market": request.form.get("market"),
        "open": request.form.get("open"),
        "close": request.form.get("close"),
        "r1": request.form.get("r1", "").split(","),
        "r2": request.form.get("r2", "").split(",")
    })

    return redirect("/admin/dashboard")


# ------------------------------------
# Change Admin Credentials
# ------------------------------------
@app.route("/admin/update-credentials", methods=["POST"])
def update_creds():
    if not session.get("admin"):
        return redirect("/admin-login")

    update_admin(
        request.form.get("new_username"),
        request.form.get("new_password")
    )

    session.clear()
    return redirect("/admin-login")


# ------------------------------------
# Run Server
# ------------------------------------
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0")
