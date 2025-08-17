from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "secretkey123"


app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///ecommerce.db'
db = SQLAlchemy(app)

# User Model
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)  # hashed password

with app.app_context():
    db.create_all()

all_products = [
    {"id": 2, "name": "Brushes", "category": "paints", "price": "$20", "img": "brushes.jpg"},
{"id": 1, "name": "Lipstick", "category": "girly", "price": "$10", "img": "lipstick.jpg"},
    {"id": 3, "name": "Necklace", "category": "jewelry", "price": "$15", "img": "necklace.jpg"},
    {"id": 4, "name": "Handbag", "category": "girly", "price": "$25", "img": "handbag.jpg"},
    {"id": 5, "name": "Trousers", "category": "girly", "price": "$22", "img": "trousers.jpg"},
    {"id": 7, "name": "Bracelet", "category": "jewelry", "price": "$12", "img": "braclet.jpg"},
    {"id": 8, "name": "SketchBook", "category": "paints", "price": "$12", "img": "sketchbook.jpg"},
    {"id": 9, "name": "Paints", "category": "paints", "price": "$12", "img": "paints.jpg"},
    {"id": 10, "name": "Markers", "category": "paints", "price": "$12", "img": "markers.jpg"},
    {"id": 11, "name": "Rings", "category": "jewelry", "price": "$12", "img": "rings.jpg"},
    {"id": 12, "name": "Clips", "category": "jewelry", "price": "$12", "img": "clips.jpg"},
    {"id": 13, "name": "Glasses", "category": "jewelry", "price": "$12", "img": "glasses.jpg"},
    {"id": 14, "name": "Tops", "category": "girly", "price": "$12", "img": "tops.jpg"},
    {"id": 15, "name": "shoes", "category": "girly", "price": "$12", "img": "shoes.jpg"},
    {"id": 16, "name": "Abaya", "category": "girly", "price": "$12", "img": "abaya.jpg"},
    {"id": 17, "name": "Canvas", "category": "paints", "price": "$12", "img": "Canvas.jpg"},
    {"id": 18, "name": "SketchPencils", "category": "paints", "price": "$12", "img": "sketchPencils.jpg"}
]

# Home Page Products
home_products = [
    {"name": "Sketchbook", "price": 12, "desc": "Having 120 Pages", "img": "sketchbook.jpg"},
    {"name": "Glasses", "price": 12, "desc": "Comfortable For Face", "img": "glasses.jpg"},
    {"name": "Lipstick", "price":  10, "desc": "Easy To apply", "img": "lipstick.jpg"},
    {"name": "Bracelet", "price": 12, "desc": "Every color IS Amazing", "img": "braclet.jpg"},
    {"name": "Brushes", "price": 20, "desc": "No Chance to Be Sticky", "img": "brushes.jpg"},
    {"name": "Rings", "price": 22, "desc": "Made With Good Metal", "img": "rings.jpg"}
]

@app.route("/")
def home():
    return render_template("index.html", products=home_products)

@app.route("/products")
def products():
    category = request.args.get("category", "all")
    if category != "all":
        filtered = [p for p in all_products if p["category"] == category]
    else:
        filtered = all_products
    return render_template("products.html", products=filtered, category=category)

@app.route("/buy/<int:product_id>")
def buy_now(product_id):
    product = next((p for p in all_products if p["id"] == product_id), None)
    if product:
        if "cart" not in session:
            session["cart"] = []
        cart = session["cart"]
        cart.append(product)
        session["cart"] = cart
    return redirect(url_for("checkout"))

@app.route("/remove/<int:product_id>")
def remove_item(product_id):
    cart = session.get("cart", [])
    for i, item in enumerate(cart):
        if item["id"] == product_id:
            del cart[i]
            break
    session["cart"] = cart
    return redirect(url_for("checkout"))

@app.route("/checkout")
def checkout():
    cart = session.get("cart", [])
    return render_template("checkout.html", cart=cart)

@app.route("/payment", methods=["GET", "POST"])
def payment():
    if request.method == "POST":
        name = request.form.get("name")
        address = request.form.get("address")
        card = request.form.get("card")
        session["cart"] = []  # clear cart
        return redirect(url_for("order_success"))
    return render_template("payment.html")

@app.route("/success")
def order_success():
    return render_template("success.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        # check agar email already exist na kare
        existing = User.query.filter_by(email=email).first()
        if existing:
            flash("Email already registered, please login!", "warning")
            return redirect(url_for("login"))

        # password hash karke save karo
        hashed_password = generate_password_hash(password)
        new_user = User(email=email, password=hashed_password)
        db.session.add(new_user)
        db.session.commit()

        flash("Registration successful! Please login.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")

# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):
            session["user_id"] = user.id
            session["user_email"] = user.email
            flash("Login successful!", "success")
            return redirect(url_for("home")) 
        else:
            flash("Invalid email or password!", "danger")

    return render_template("login.html")

# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(debug=True)
