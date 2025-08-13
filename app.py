from flask import Flask, render_template, redirect, url_for, flash, session, request
from werkzeug.security import generate_password_hash, check_password_hash
from forms import RegistrationForm, LoginForm

app = Flask(__name__)
app.secret_key = "change-me-please"  # replace for production

# Demo in-memory "database"
users = {}  # key: email, value: {"name": str, "password_hash": str}

@app.route("/", methods=["GET"])
def home():
    return redirect(url_for("register_login"))

@app.route("/register-login", methods=["GET", "POST"])
def register_login():
    reg_form = RegistrationForm(prefix="reg")
    login_form = LoginForm(prefix="log")

    # Handle Registration
    if reg_form.validate_on_submit() and reg_form.submit_reg.data:
        email = reg_form.email.data.lower()
        if email in users:
            flash("Email already registered. Please log in.", "warning")
        else:
            users[email] = {
                "name": reg_form.name.data.strip(),
                "password_hash": generate_password_hash(reg_form.password.data)
            }
            flash("Registration successful! You can now log in.", "success")
        return redirect(url_for("register_login"))

    # Handle Login
    if login_form.validate_on_submit() and login_form.submit_log.data:
        email = login_form.email.data.lower()
        user = users.get(email)
        if not user or not check_password_hash(user["password_hash"], login_form.password.data):
            flash("Invalid email or password.", "danger")
            return redirect(url_for("register_login"))
        session["user_email"] = email
        session["user_name"] = user["name"]
        return redirect(url_for("success"))

    return render_template("register.html", reg_form=reg_form, login_form=login_form)

@app.route("/success")
def success():
    if "user_email" not in session:
        flash("Please log in first.", "info")
        return redirect(url_for("register_login"))
    return render_template("success.html", name=session.get("user_name"))

@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out.", "info")
    return redirect(url_for("register_login"))

if __name__ == "__main__":
    app.run(debug=True)
