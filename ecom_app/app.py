from flask import Flask, request, jsonify, render_template
import sqlite3

app = Flask(__name__)

# ----------------------------
# DB CONNECTION
# ----------------------------
def get_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn


# ----------------------------
# INIT DB
# ----------------------------
def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price INTEGER NOT NULL
        )
    """)
    conn.close()

init_db()


# ----------------------------
# UI
# ----------------------------
@app.route("/")
def home():
    return render_template("index.html")


# ----------------------------
# CREATE PRODUCT
# ----------------------------
@app.route("/products", methods=["POST"])
def create_product():
    data = request.json

    # ✅ Validation
    if not data.get("name") or not data.get("price"):
        return jsonify({"error": "Name and price required"}), 400

    conn = get_db()
    conn.execute(
        "INSERT INTO products (name, price) VALUES (?, ?)",
        (data["name"], data["price"])
    )
    conn.commit()
    conn.close()

    return jsonify({"message": "Product created"}), 201


# ----------------------------
# GET ALL PRODUCTS
# ----------------------------
@app.route("/products", methods=["GET"])
def get_products():
    conn = get_db()

    # 🔍 Optional search
    search = request.args.get("search")

    if search:
        products = conn.execute(
            "SELECT * FROM products WHERE name LIKE ?",
            (f"%{search}%",)
        ).fetchall()
    else:
        products = conn.execute("SELECT * FROM products").fetchall()

    conn.close()

    return jsonify([dict(row) for row in products])


# ----------------------------
# GET SINGLE PRODUCT
# ----------------------------
@app.route("/products/<int:pid>", methods=["GET"])
def get_product(pid):
    conn = get_db()
    product = conn.execute(
        "SELECT * FROM products WHERE id = ?", (pid,)
    ).fetchone()
    conn.close()

    if product:
        return jsonify(dict(product))
    return jsonify({"error": "Product not found"}), 404


# ----------------------------
# UPDATE PRODUCT
# ----------------------------
@app.route("/products/<int:pid>", methods=["PUT"])
def update_product(pid):
    data = request.json

    if not data.get("name") or not data.get("price"):
        return jsonify({"error": "Name and price required"}), 400

    conn = get_db()
    conn.execute(
        "UPDATE products SET name = ?, price = ? WHERE id = ?",
        (data["name"], data["price"], pid)
    )
    conn.commit()
    conn.close()

    return jsonify({"message": "Product updated"})


# ----------------------------
# DELETE PRODUCT
# ----------------------------
@app.route("/products/<int:pid>", methods=["DELETE"])
def delete_product(pid):
    conn = get_db()
    conn.execute("DELETE FROM products WHERE id = ?", (pid,))
    conn.commit()
    conn.close()

    return jsonify({"message": "Product deleted"})


# ----------------------------
# TOTAL PRICE (FUN FEATURE)
# ----------------------------
@app.route("/products/total", methods=["GET"])
def total_price():
    conn = get_db()
    result = conn.execute("SELECT SUM(price) as total FROM products").fetchone()
    conn.close()

    return jsonify({"total_price": result["total"] or 0})


# ----------------------------
if __name__ == "__main__":
    app.run(debug=True)