from flask import Flask, render_template, request, redirect, url_for,session
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"   
DATABASE = "database.db"

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def create_tables():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            category TEXT,
            price REAL,
            stock INTEGER,
            sold INTEGER DEFAULT 0
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            address TEXT,
            product TEXT,
            category TEXT,
            quantity INTEGER,
            price REAL,
            order_date TEXT
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS suppliers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            phone TEXT,
            address TEXT
        )
    """)

    conn.commit()
    conn.close()

@app.route("/")
def login_page():
    return render_template("index.html")

@app.route("/login", methods=["POST"])
def login():
    conn = get_db()
    user = conn.execute(
        "SELECT * FROM users WHERE username=? AND password=?",
        (request.form["username"], request.form["password"])
    ).fetchone()
    conn.close()

    if user:
        return redirect(url_for("dashboard"))
    return "Invalid Username or Password"

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        conn = get_db()
        try:
            conn.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                (request.form["username"], request.form["password"])
            )
            conn.commit()
        except sqlite3.IntegrityError:
            return "Username already exists"
        finally:
            conn.close()

        return redirect(url_for("login_page"))

    return render_template("register.html")

from datetime import date
from flask import render_template

def dashboard():
    conn = get_db()
    total_products = conn.execute(
        "SELECT COUNT(*) FROM products"
    ).fetchone()[0]


    total_stock = conn.execute(
        "SELECT SUM(stock) FROM products"
    ).fetchone()[0] or 0


    
    today = date.today().strftime("%Y-%m-%d")
    order_today = conn.execute(
        "SELECT COUNT(*) FROM orders WHERE order_date = ?",
        (today,)
    ).fetchone()[0] or 0
    

    revenue = conn.execute(
        "SELECT SUM(price * quantity) FROM orders"
    ).fetchone()[0] or 0

    conn.close()

    return render_template(
        "dashboard.html",
        total_products=total_products,
        total_stock=total_stock,
        order_today=order_today,
        revenue=revenue
    )
@app.route("/dashboard")
def dashboard():
    conn = get_db()
    total_products = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    total_stock = conn.execute("SELECT SUM(stock) FROM products").fetchone()[0] or 0
    total_categories = conn.execute("SELECT COUNT(*) FROM categories").fetchone()[0]
    today = date.today().strftime("%Y-%m-%d")
    order_today = conn.execute(
        "SELECT COUNT(*) FROM orders WHERE order_date = ?",
        (today,)
    ).fetchone()[0] or 0
    
    revenue = conn.execute(
        "SELECT SUM(price * quantity) FROM orders"
    ).fetchone()[0] or 0

    conn.close()

    return render_template(
        "dashboard.html",
        total_products=total_products,
        total_stock=total_stock,
        total_categories=total_categories,
        order_today=order_today,
        revenue=revenue
    )

@app.route("/products")
def products():
    conn = get_db()
    products = conn.execute("SELECT * FROM products").fetchall()
    categories = conn.execute("SELECT * FROM categories").fetchall()
    conn.close()
    return render_template("products.html", products=products, categories=categories)

@app.route("/add_product", methods=["GET", "POST"])
def add_product():
    conn = get_db()
    if request.method == "POST":
        conn.execute(
            "INSERT INTO products (name, category, price, stock) VALUES (?, ?, ?, ?)",
            (
                request.form["name"],
                request.form["category"],
                float(request.form["price"]),
                int(request.form["stock"])
            )
        )
        conn.commit()
        conn.close()
        return redirect(url_for("products"))

    categories = conn.execute("SELECT * FROM categories").fetchall()
    conn.close()
    return render_template("add_product.html", categories=categories)

@app.route("/edit_product/<int:id>", methods=["GET", "POST"])
def edit_product(id):
    conn = get_db()
    if request.method == "POST":
        conn.execute("""
            UPDATE products 
            SET name=?, category=?, price=?, stock=? 
            WHERE id=?
        """, (
            request.form["name"],
            request.form["category"],
            float(request.form["price"]),
            int(request.form["stock"]),
            id
        ))
        conn.commit()
        conn.close()
        return redirect(url_for("products"))

    product = conn.execute("SELECT * FROM products WHERE id=?", (id,)).fetchone()
    categories = conn.execute("SELECT * FROM categories").fetchall()
    conn.close()
    return render_template("edit_product.html", product=product, categories=categories)

@app.route("/delete_product/<int:id>")
def delete_product(id):
    conn = get_db()
    conn.execute("DELETE FROM products WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for("products"))

@app.route("/categories", methods=["GET", "POST"])
def categories():
    conn = get_db()
    if request.method == "POST":
        conn.execute(
            "INSERT INTO categories (name) VALUES (?)",
            (request.form["name"],)
        )
        conn.commit()
        conn.close()
        return redirect(url_for("categories"))

    categories = conn.execute("SELECT * FROM categories").fetchall()
    conn.close()
    return render_template("categories.html", categories=categories)

@app.route("/edit_category/<int:id>", methods=["GET", "POST"])
def edit_category(id):
    conn = get_db()
    if request.method == "POST":
        conn.execute(
            "UPDATE categories SET name=? WHERE id=?",
            (request.form["name"], id)
        )
        conn.commit()
        conn.close()
        return redirect(url_for("categories"))

    category = conn.execute("SELECT * FROM categories WHERE id=?", (id,)).fetchone()
    conn.close()
    return render_template("edit_category.html", category=category)

@app.route("/delete_category/<int:id>")
def delete_category(id):
    conn = get_db()
    conn.execute("DELETE FROM categories WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for("categories"))

@app.route("/")
def index():
    """Home page - redirect to orders"""
    return redirect(url_for("orders"))

@app.route("/orders")
def orders():
    """Display all orders"""
    conn = get_db()
    orders = conn.execute(
        "SELECT * FROM orders ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return render_template("orders.html", orders=orders)

@app.route("/add-sample-order")
def add_sample_order():
    """Add a sample order to the database"""
    conn = get_db()
    conn.execute("""
        INSERT INTO orders 
        (name, address, product, category, quantity, price, order_date)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        "Vicky",
        "Trichy",
        "Shirts",
        "Cotton",
        2,
        200.00,
        "2024-10-10"
    ))
    conn.commit()
    conn.close()
    return redirect(url_for("orders"))

@app.route("/add_order", methods=["GET", "POST"])
def add_order():
    if request.method == "POST":
        conn = get_db()
        conn.execute("""
            INSERT INTO orders (name, address, product, category, quantity, price, order_date)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            request.form["name"],
            request.form["address"],
            request.form["product"],
            request.form["category"],
            int(request.form["quantity"]),
            float(request.form["price"]),
            request.form["order_date"]
        ))
        conn.commit()
        conn.close()
        return redirect(url_for("orders"))

    return render_template("add_order.html")  

@app.route("/suppliers")
def suppliers():
    search = request.args.get("search", "")
    conn = get_db()
    suppliers = conn.execute(
        "SELECT * FROM suppliers WHERE name LIKE ?",
        ('%' + search + '%',)
    ).fetchall()
    conn.close()
    return render_template("suppliers.html", suppliers=suppliers)

@app.route("/add-supplier", methods=["GET", "POST"])
def add_supplier():
    if request.method == "POST":
        conn = get_db()
        conn.execute("""
            INSERT INTO suppliers (name, email, phone, address)
            VALUES (?, ?, ?, ?)
        """, (
            request.form["name"],
            request.form["email"],
            request.form["phone"],
            request.form["address"]
        ))
        conn.commit()
        conn.close()
        return redirect(url_for("suppliers"))

    return render_template("add_supplier.html")

@app.route("/edit-supplier/<int:id>", methods=["GET", "POST"])
def edit_supplier(id):
    conn = get_db()
    supplier = conn.execute(
        "SELECT * FROM suppliers WHERE id=?", (id,)
    ).fetchone()

    if request.method == "POST":
        conn.execute("""
            UPDATE suppliers
            SET name=?, email=?, phone=?, address=?
            WHERE id=?
        """, (
            request.form["name"],
            request.form["email"],
            request.form["phone"],
            request.form["address"],
            id
        ))
        conn.commit()
        conn.close()
        return redirect(url_for("suppliers"))

    conn.close()
    return render_template("edit_supplier.html", supplier=supplier)

@app.route("/delete-supplier/<int:id>")
def delete_supplier(id):
    conn = get_db()
    conn.execute("DELETE FROM suppliers WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for("suppliers"))
user_data = {
    "name": "Vigneshwaran",
    "email": "admin@example.com"
}

@app.route("/profile")
def profile():
    return render_template("profile.html", user=user_data)

@app.route("/logout")
def logout():
    return redirect(url_for("index")) 
if __name__ == "__main__":
    create_tables()
    app.run(debug=True)