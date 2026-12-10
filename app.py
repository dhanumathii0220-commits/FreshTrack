 
from flask import Flask, render_template, request, redirect, session, flash
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import date, datetime

app = Flask(__name__)
app.secret_key = "freshtrack_demo_secret"

DB = "freshtrack.db"


def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()

    conn.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT DEFAULT 'customer'
    );

    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        price REAL NOT NULL,
        category TEXT,
        quantity INTEGER DEFAULT 0,
        expiry_date TEXT
    );

    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        customer_name TEXT,
        phone TEXT,
        address TEXT,
        order_type TEXT,
        total REAL,
        status TEXT DEFAULT 'Placed',
        created_at TEXT
    );

    CREATE TABLE IF NOT EXISTS order_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER,
        product_id INTEGER,
        product_name TEXT,
        quantity INTEGER,
        price REAL
    );

    CREATE TABLE IF NOT EXISTS sales (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_name TEXT,
        quantity INTEGER,
        amount REAL,
        sale_type TEXT,
        created_at TEXT
    );

    CREATE TABLE IF NOT EXISTS suppliers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        supplier_name TEXT,
        phone TEXT,
        email TEXT,
        address TEXT,
        products TEXT
    );
    """)

    conn.commit()
    conn.close()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        if len(password) < 8:
            flash("Password must contain 8 characters.")
            return redirect("/register")

        conn = get_db()

        try:
            conn.execute(
                "INSERT INTO users (name,email,password) VALUES (?,?,?)",
                (name, email, generate_password_hash(password))
            )
            conn.commit()
            flash("Registration successful!")
            return redirect("/login")

        except sqlite3.IntegrityError:
            flash("Email already registered.")

        finally:
            conn.close()

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        conn = get_db()
        user = conn.execute(
            "SELECT * FROM users WHERE email=?",
            (email,)
        ).fetchone()
        conn.close()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            session["role"] = user["role"]
            return redirect("/")

        flash("Invalid email or password.")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# -------- PRODUCT SHOPPING --------

@app.route("/products")
def products():
    conn = get_db()
    items = conn.execute(
        "SELECT * FROM products ORDER BY name"
    ).fetchall()
    conn.close()

    return render_template("products.html", products=items)


# -------- ADD TO CART --------

@app.route("/add-to-cart/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):
    if "user_id" not in session:
        return redirect("/login")

    quantity = int(request.form.get("quantity", 1))

    if quantity < 1:
        flash("Invalid quantity.")
        return redirect("/products")

    conn = get_db()
    product = conn.execute(
        "SELECT * FROM products WHERE id=?",
        (product_id,)
    ).fetchone()
    conn.close()

    if not product or product["quantity"] < quantity:
        flash("Insufficient stock.")
        return redirect("/products")

    cart_data = session.get("cart", {})
    key = str(product_id)
    cart_data[key] = cart_data.get(key, 0) + quantity

    session["cart"] = cart_data

    flash("Product added to cart.")
    return redirect("/cart")


# -------- VIEW CART --------

@app.route("/cart")
def cart():
    if "user_id" not in session:
        return redirect("/login")

    cart_data = session.get("cart", {})
    cart_items = []
    total = 0

    conn = get_db()

    for product_id, quantity in cart_data.items():
        product = conn.execute(
            "SELECT * FROM products WHERE id=?",
            (product_id,)
        ).fetchone()

        if product:
            subtotal = product["price"] * quantity

            cart_items.append({
                "id": product["id"],
                "name": product["name"],
                "price": product["price"],
                "quantity": quantity,
                "subtotal": subtotal
            })

            total += subtotal

    conn.close()

    return render_template(
        "cart.html",
        cart_items=cart_items,
        total=total
    )


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
