import os
from flask import Flask, render_template, request, redirect, url_for, jsonify
from datetime import datetime

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev")

# In-memory store: list of dicts
items = []
next_id = 1

# Hardcoded default roommates for demo
roommates = ["Alice", "Bob", "Charlie"]

def estimate_total():
    total = 0.0
    for item in items:
        if not item["purchased"] and item.get("price"):
            total += item["price"]
    return round(total, 2)

@app.route("/")
def index():
    total = estimate_total()
    return render_template("index.html", items=items, roommates=roommates, total=total)

@app.route("/add", methods=["POST"])
def add_item():
    global next_id
    name = request.form.get("name", "").strip()
    added_by = request.form.get("added_by", "").strip()
    price_str = request.form.get("price", "").strip()
    if not name or not added_by:
        return redirect(url_for("index"))
    price = None
    if price_str:
        try:
            price = float(price_str)
        except ValueError:
            price = None
    new_item = {
        "id": next_id,
        "name": name,
        "added_by": added_by,
        "price": price,
        "purchased": False,
        "purchased_by": None,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M")
    }
    items.append(new_item)
    next_id += 1
    return redirect(url_for("index"))

@app.route("/purchase/<int:item_id>", methods=["POST"])
def purchase_item(item_id):
    purchaser = request.form.get("purchaser", "").strip()
    for item in items:
        if item["id"] == item_id:
            item["purchased"] = True
            item["purchased_by"] = purchaser if purchaser else None
            break
    return redirect(url_for("index"))

@app.route("/delete/<int:item_id>", methods=["POST"])
def delete_item(item_id):
    global items
    items = [item for item in items if item["id"] != item_id]
    return redirect(url_for("index"))

@app.route("/reset", methods=["POST"])
def reset_all():
    global items, next_id
    items = []
    next_id = 1
    return redirect(url_for("index"))

@app.route("/api/items")
def api_items():
    return jsonify(items)

if __name__ == "__main__":
    app.run(debug=True)
