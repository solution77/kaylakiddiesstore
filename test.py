from flask import Flask, session
import secrets

app = Flask(__name__)
app.secret_key = "dexxz-venev"


def get_user_hash() -> str:
    user_hash = session.get("user_hash")
    if not user_hash:
        user_hash = secrets.token_hex(16)
        session["user_hash"] = user_hash
    return user_hash




def save_cart_item_to_db(user_hash: str, item_id: int, qty: int = 1):
    print(f"dummy. implement ur sqlalchemy her")



@app.route("/add-to-cart/<int:item_id>")
def add_to_cart(item_id):
    user_hash = get_user_hash()
    save_cart_item_to_db(user_hash, item_id)
    return f"Added item {item_id} for {user_hash}"



@app.route("/clear-guest")
def clear_guest():
    session.pop("user_hash", None)
    return "Guest session cleared"






@app.route("/cart")
def cart():
    user_hash = get_user_hash()
    # items = CartItem.query.filter_by(user_hash=user_hash).all()
    # return render_template("cart.html", items=items)



if __name__ == "__main__":
    app.run(debug=True)