import os
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, abort
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "change-this-local-development-key")
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///stylerack.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    category = db.Column(db.String(40), nullable=False)
    description = db.Column(db.Text, default="")
    price = db.Column(db.Float, nullable=False)
    image_url = db.Column(db.String(500), default="")
    stock = db.Column(db.Integer, default=10)

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    total = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(40), default="Order placed")
    items_text = db.Column(db.Text, nullable=False)
    user = db.relationship("User", backref="orders")

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.", "info")
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        user = db.session.get(User, session.get("user_id"))
        if not user or not user.is_admin:
            abort(403)
        return fn(*args, **kwargs)
    return wrapper

def cart_details():
    cart = session.get("cart", {})
    rows, total, count = [], 0, 0
    for key, quantity in cart.items():
        product = db.session.get(Product, int(key))
        if product and quantity > 0:
            subtotal = product.price * quantity
            rows.append({"product": product, "quantity": quantity, "subtotal": subtotal})
            total += subtotal
            count += quantity
    return rows, total, count

@app.context_processor
def inject_cart():
    _, total, count = cart_details()
    user = db.session.get(User, session.get("user_id")) if session.get("user_id") else None
    return {"cart_count": count, "current_user": user}

@app.route("/")
def home():
    featured = Product.query.order_by(Product.id.desc()).limit(8).all()
    return render_template("index.html", products=featured)

@app.route("/products")
def products():
    category = request.args.get("category", "all")
    search = request.args.get("q", "").strip()
    query = Product.query
    if category != "all":
        query = query.filter_by(category=category)
    if search:
        query = query.filter(Product.name.ilike(f"%{search}%"))
    return render_template("products.html", products=query.order_by(Product.name).all(),
                           category=category, search=search)

@app.route("/product/<int:product_id>")
def product_detail(product_id):
    product = db.session.get(Product, product_id) or abort(404)
    return render_template("product_detail.html", product=product)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or not email or len(password) < 8:
            flash("Enter your name and email, and use a password with at least 8 characters.", "error")
        elif User.query.filter_by(email=email).first():
            flash("An account with that email already exists.", "error")
        else:
            user = User(name=name, email=email, password_hash=generate_password_hash(password))
            db.session.add(user)
            db.session.commit()
            session["user_id"] = user.id
            flash("Welcome to StyleRack!", "success")
            return redirect(url_for("home"))
    return render_template("auth.html", mode="register")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password_hash, request.form.get("password", "")):
            session["user_id"] = user.id
            flash("You are now logged in.", "success")
            return redirect(url_for("admin") if user.is_admin else url_for("home"))
        flash("Email or password is incorrect.", "error")
    return render_template("auth.html", mode="login")

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("home"))

@app.route("/cart")
def cart():
    rows, total, _ = cart_details()
    return render_template("cart.html", rows=rows, total=total)

@app.route("/cart/add/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):
    product = db.session.get(Product, product_id) or abort(404)
    cart = session.get("cart", {})
    key = str(product_id)
    if int(cart.get(key, 0)) < product.stock:
        cart[key] = int(cart.get(key, 0)) + 1
        session["cart"] = cart
        flash(f"{product.name} added to your bag.", "success")
    else:
        flash("Sorry, that is the available stock.", "error")
    return redirect(request.referrer or url_for("products"))

@app.route("/cart/update/<int:product_id>", methods=["POST"])
def update_cart(product_id):
    cart = session.get("cart", {})
    key = str(product_id)
    try:
        quantity = int(request.form.get("quantity", 1))
    except ValueError:
        quantity = 1
    product = db.session.get(Product, product_id)
    if not product or quantity <= 0:
        cart.pop(key, None)
    else:
        cart[key] = min(quantity, product.stock)
    session["cart"] = cart
    return redirect(url_for("cart"))

@app.route("/checkout", methods=["GET", "POST"])
@login_required
def checkout():
    rows, total, _ = cart_details()
    if not rows:
        flash("Your bag is empty.", "info")
        return redirect(url_for("products"))
    if request.method == "POST":
        summary = "; ".join(f"{r['product'].name} x {r['quantity']}" for r in rows)
        order = Order(user_id=session["user_id"], total=total, items_text=summary)
        for row in rows:
            row["product"].stock -= row["quantity"]
        db.session.add(order)
        db.session.commit()
        session["cart"] = {}
        flash("Your demo order has been placed successfully. No payment was taken.", "success")
        return redirect(url_for("my_orders"))
    return render_template("checkout.html", rows=rows, total=total)

@app.route("/orders")
@login_required
def my_orders():
    orders = Order.query.filter_by(user_id=session["user_id"]).order_by(Order.id.desc()).all()
    return render_template("orders.html", orders=orders)

@app.route("/admin")
@admin_required
def admin():
    return render_template("admin.html", products=Product.query.order_by(Product.id.desc()).all(),
                           orders=Order.query.order_by(Order.id.desc()).all())

@app.route("/admin/product", methods=["POST"])
@admin_required
def admin_add_product():
    try:
        product = Product(
            name=request.form["name"].strip(),
            category=request.form["category"],
            description=request.form.get("description", "").strip(),
            price=float(request.form["price"]),
            image_url=request.form.get("image_url", "").strip(),
            stock=max(0, int(request.form.get("stock", 0)))
        )
        if not product.name or product.price < 0:
            raise ValueError()
        db.session.add(product)
        db.session.commit()
        flash("Product added.", "success")
    except (KeyError, ValueError):
        flash("Please enter valid product details.", "error")
    return redirect(url_for("admin"))

@app.route("/admin/order/<int:order_id>", methods=["POST"])
@admin_required
def update_order(order_id):
    order = db.session.get(Order, order_id) or abort(404)
    status = request.form.get("status")
    if status in {"Order placed", "Processing", "Shipped", "Delivered", "Cancelled"}:
        order.status = status
        db.session.commit()
    return redirect(url_for("admin"))

def seed_database():
    db.create_all()
    if Product.query.count() == 0:
        demo_products = [
            ("Linen Everyday Shirt", "women", "A relaxed-fit linen shirt for everyday styling.", 1299, "https://images.unsplash.com/photo-1598554747436-c9293d6a588f?w=800", 12),
            ("Classic Tailored Blazer", "women", "A polished layer for work and weekends.", 2499, "https://images.unsplash.com/photo-1591047139829-d91aecb6caea?w=800", 8),
            ("Soft Knit Sweater", "women", "A comfortable knit with a clean silhouette.", 1799, "https://images.unsplash.com/photo-1576566588028-4147f3842f27?w=800", 10),
            ("Everyday Denim", "women", "Versatile denim made for daily wear.", 1899, "https://images.unsplash.com/photo-1541099649105-f69ad21f3246?w=800", 14),
            ("Relaxed Cotton Tee", "men", "A soft cotton essential.", 799, "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=800", 20),
            ("Modern Oxford Shirt", "men", "A timeless button-down shirt.", 1499, "https://images.unsplash.com/photo-1596755094514-f87e34085b2c?w=800", 10),
            ("Weekend Overshirt", "men", "An easy layer for relaxed looks.", 1999, "https://images.unsplash.com/photo-1618354691373-d851c5c3a990?w=800", 7),
            ("Classic Chinos", "men", "Clean-cut trousers with all-day comfort.", 1699, "https://images.unsplash.com/photo-1473966968600-fa801b869a1a?w=800", 9),
            ("Minimal Shoulder Bag", "accessories", "A compact bag for everyday essentials.", 1599, "https://images.unsplash.com/photo-1584917865442-de89df76afd3?w=800", 6),
            ("Everyday Sunglasses", "accessories", "A versatile finishing touch.", 999, "https://images.unsplash.com/photo-1511499767150-a48a237f0083?w=800", 15),
            ("Classic Wrist Watch", "accessories", "A simple, understated accessory.", 2199, "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=800", 5),
            ("Leather Card Holder", "accessories", "A slim everyday essential.", 699, "https://images.unsplash.com/photo-1627123424574-724758594e93?w=800", 18),
        ]
        for item in demo_products:
            db.session.add(Product(name=item[0], category=item[1], description=item[2],
                                   price=item[3], image_url=item[4], stock=item[5]))
        db.session.commit()

    admin_email = os.environ.get("STYLERACK_ADMIN_EMAIL", "admin@stylerack.local")
    admin_password = os.environ.get("STYLERACK_ADMIN_PASSWORD", "ChangeThisAdmin123")
    if not User.query.filter_by(email=admin_email).first():
        db.session.add(User(name="StyleRack Admin", email=admin_email,
                            password_hash=generate_password_hash(admin_password), is_admin=True))
        db.session.commit()

with app.app_context():
    seed_database()

if __name__ == "__main__":
    app.run(debug=True)
