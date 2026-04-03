import os, uuid
import requests
from flask import Flask, abort, render_template, redirect, url_for, flash, request, jsonify,session
from flask_bootstrap import Bootstrap5
from flask_login import UserMixin, login_user, LoginManager, current_user, logout_user, login_required
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import relationship, DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, ForeignKey, DateTime
from functools import wraps
from flask_mail import Mail, Message
# from sqlalchemy.testing.suite.test_reflection import metadata
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
from flask_wtf.csrf import CSRFProtect
import hmac
import hashlib
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from itsdangerous  import URLSafeTimedSerializer

load_dotenv()

paystack_url = os.getenv("PAYSTACK_URL")
paystack_key = os.getenv("PAYSTACK_LIVE_KEY")
admin_email = os.getenv("ADMIN_EMAIL")
mail_username=os.getenv("MAIL_USERNAME")
mail_password=os.getenv("MAIL_PASSWORD")
secret_key=os.getenv("SECRET_KEY")

headers = {
    "Authorization": f"Bearer {paystack_key}",
    "Content-Type": "application/json",
}

app = Flask(__name__)
application = app

app.config['SECRET_KEY'] = secret_key
Bootstrap5(app)
csrf = CSRFProtect(app)
serializer = URLSafeTimedSerializer(app.config['SECRET_KEY'])

app.config.update(
    MAIL_SERVER='smtp.gmail.com',
    MAIL_PORT=587,
    MAIL_USE_TLS=True,
    MAIL_USERNAME=mail_username,
    MAIL_PASSWORD=mail_password,
)

mail = Mail(app)

login_manager = LoginManager()
login_manager.init_app(app)

def to_wat(dt):
    if dt is None:
        return ""
    return dt.astimezone(ZoneInfo("Africa/Lagos"))

@login_manager.user_loader
def load_user(user_id: str):
    # Flask-Login passes a string; your PK is int → cast carefully
    try:
        return db.session.get(User, int(user_id))
    except (TypeError, ValueError):
        return None

class Base(DeclarativeBase):
    pass
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///shop.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(model_class=Base)
db.init_app(app)

class Item(db.Model):
    __tablename__="item"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(1000), nullable=False)
    img_url: Mapped[str] = mapped_column(String(250))
    category: Mapped[str] = mapped_column(String(1000))
    price: Mapped[int] = mapped_column(Integer)
    user_cart: Mapped[list["UserCart"]] = relationship(back_populates="user_item")
    variants: Mapped[list["Variants"]] = relationship(back_populates="items", cascade="all, delete-orphan")

    order_items: Mapped[list["OrderItem"]] = relationship(back_populates="item")

class Variants(db.Model):
    __tablename__="variants"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    color: Mapped[str] = mapped_column(String(100))
    size: Mapped[str] = mapped_column(String(100))
    item_id: Mapped[int] = mapped_column(ForeignKey("item.id"))
    items: Mapped["Item"] = relationship(back_populates="variants")
    user_cart: Mapped[list["UserCart"]] = relationship(back_populates="variant")

    order_items: Mapped[list["OrderItem"]] = relationship(back_populates="variant")

class User(UserMixin, db.Model):
    __tablename__ = "user"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(100), unique=True)
    password: Mapped[str] = mapped_column(String(100))
    name: Mapped[str] = mapped_column(String(1000))
    user_cart: Mapped[list["UserCart"]] = relationship(back_populates="customer")

    orders: Mapped[list["Order"]] = relationship(back_populates="user")

class UserCart(db.Model):
    __tablename__="user_cart"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    customer: Mapped["User"] = relationship(back_populates="user_cart")
    customer_id: Mapped[int] = mapped_column(ForeignKey("user.id"))
    item_id: Mapped[int] = mapped_column(ForeignKey("item.id"))
    user_item: Mapped["Item"] = relationship(back_populates="user_cart")

    variant_id: Mapped[int] = mapped_column(ForeignKey("variants.id"))
    variant: Mapped["Variants"] = relationship(back_populates="user_cart")

    quantity: Mapped[int] = mapped_column(Integer, default=1)

    # class SuccessfulOrder(db.Model):
    #     __tablename__="successful_order"

class Order(db.Model):
    __tablename__="orders"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    reference: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        index=True
    )

    amount: Mapped[int] = mapped_column(Integer)  # stored in naira
    currency: Mapped[str] = mapped_column(String(10), default="NGN")
    status: Mapped[str] = mapped_column(String(50), default="pending")

    email: Mapped[str] = mapped_column(String(120))
    phone: Mapped[str] = mapped_column(String(50))
    address: Mapped[str] = mapped_column(String(255))
    country: Mapped[str] = mapped_column(String(100))
    state: Mapped[str] = mapped_column(String(100))

    user_id: Mapped[int | None] = mapped_column(
        ForeignKey("user.id"),
        nullable=True
    )
    user: Mapped["User"] = relationship(back_populates="orders")

    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
    items: Mapped[list["OrderItem"]] = relationship(back_populates="order",
    cascade="all, delete-orphan")

class OrderItem(db.Model):
    __tablename__ = "order_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"))
    order: Mapped["Order"] = relationship(back_populates="items")

    item_id: Mapped[int] = mapped_column(ForeignKey("item.id"))
    item: Mapped["Item"] = relationship(back_populates="order_items")

    variant_id: Mapped[int | None] = mapped_column(
        ForeignKey("variants.id"),
        nullable=True
    )
    variant: Mapped["Variants"] = relationship(back_populates="order_items")

    quantity: Mapped[int] = mapped_column(Integer)
    price: Mapped[int] = mapped_column(Integer)

    # snapshot fields (VERY IMPORTANT)
    item_name: Mapped[str] = mapped_column(String(255))
    item_image: Mapped[str] = mapped_column(String(255))


with app.app_context():
    db.create_all()

app.jinja_env.globals.update(to_wat=to_wat)

def admin_only(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            abort(403)

        if not admin_email or current_user.email != admin_email:
            abort(403)

        return f(*args, **kwargs)
    return decorated_function

@app.context_processor
def inject_cat_count():
    if current_user.is_authenticated:
        cart_count = sum(item.quantity for item in current_user.user_cart)
        return dict(cart_count=cart_count)
    return dict(cart_count=0)

from datetime import datetime

@app.context_processor
def inject_year():
    return dict(current_year=datetime.now().year)


@app.route('/')
def home():
    result = db.session.execute(db.select(Item))
    all_items = result.scalars().all()

    categories = sorted({item.category for item in all_items})

    return render_template("index.html", all_items=all_items, current_user=current_user,categories=categories, logged_in=current_user.is_authenticated)

@app.route('/category/<cat>')
def specific(cat):
    result = db.session.execute(db.select(Item))
    all_items = result.scalars().all()
    result = db.session.execute(db.select(Item).where(Item.category==cat))
    specific_category = result.scalars().all()

    categories = sorted({item.category for item in all_items})

    return render_template('index.html', specific_category=specific_category, all_items=all_items, current_user=current_user, categories=categories,logged_in=current_user.is_authenticated)

@app.route('/display/<id>')
def display(id):
    item = db.session.get(Item, id)

    if not item:
        abort(404)

    return render_template("item.html", item=item,current_user=current_user)

@app.route('/cart', methods=["GET","POST"])
def cart():
    if not current_user.is_authenticated:
        return render_template('cart.html', logged_in=False)

    id = request.args.get("id")
    qty = request.args.get("qty")
    variants = request.args.get("variant")

    variant = None
    if variants:
        variant = Variants.query.filter_by(item_id=id,size=variants.split(" - ")[0],color=variants.split(" - ")[1]).first()

    if id and qty and variant:
        item = db.session.get(Item, id)

        existing_cart = UserCart.query.filter_by(customer_id=current_user.id,item_id=id,variant_id=variant.id).first()
        if existing_cart:
            existing_cart.quantity += int(qty)
        else:
            new_item = UserCart(
                customer_id=current_user.id,
                item_id=id,
                quantity=int(qty),
                variant_id=variant.id
            )
            db.session.add(new_item)
        db.session.commit()
    cart_items = UserCart.query.filter_by(customer_id=current_user.id).all()
    return render_template('cart.html', cart_items=cart_items, logged_in=True)



@app.route('/login', methods=["GET","POST"])
def login():
    if request.method == "POST":
        email=request.form['email']
        password=request.form['password']
        user = db.session.execute(db.select(User).where(User.email == email)).scalar()

        if user:
            if check_password_hash(user.password, password):
                login_user(user)
                return redirect(url_for('home'))
            else:
                flash("Password incorrect. Please try again")
                return redirect(url_for("login"))
        else:
            flash("Email doesn't exist")
            return redirect(url_for("register"))

    return render_template('login.html', current_user=current_user)

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('home'))

@app.route('/register', methods=["GET","POST"])
def register():
    if request.method=="POST":
        existing_user = db.session.execute(db.select(User).where(User.email==request.form["email"])).scalar()
        if existing_user:
            flash("User already exists.Please login")
            return redirect(url_for("login"))
        elif request.form['confirm_password'] != request.form['password']:
            flash("Passwords doesn't match")
            return redirect(url_for('register'))
        else:
            new_user = User(
                email=request.form["email"],
                password=generate_password_hash(request.form["password"], method='pbkdf2:sha256', salt_length=8),
                name=request.form["name"]
            )

            db.session.add(new_user)
            db.session.commit()
            login_user(new_user)
            return redirect(url_for('home'))
    return render_template('register.html', current_user=current_user)

@app.route('/sync_cart', methods=['POST'])
@login_required
def sync_cart():
    data = request.get_json() or {}
    items = data.get("items", [])

    if not items:
        return jsonify(success=True, message="No items to sync")

    for it in items:
        # validate and normalize incoming fields
        try:
            product_id = int(it.get("productId"))
        except (TypeError, ValueError):
            app.logger.warning('Invalid productId in sync payload: %s', it)
            continue

        qty = int(it.get("quantity", 1))

        # Prefer numeric variant_id if provided by the client
        variant = None
        variant_id = it.get('variant_id') or it.get('variantId')
        if variant_id is not None:
            try:
                vid = int(variant_id)
                variant = Variants.query.get(vid)
                # ensure variant belongs to the product we're syncing
                if variant and variant.item_id != product_id:
                    app.logger.warning('Variant id %s does not belong to product %s', vid, product_id)
                    variant = None
            except (TypeError, ValueError):
                variant = None

        # fallback to parsing a human-readable variant string "SIZE - COLOR"
        if not variant:
            variant_str = it.get("variant", "")
            parts = [p.strip() for p in variant_str.split(" - ")] if variant_str else []
            size = parts[0] if len(parts) > 0 else None
            color = parts[1] if len(parts) > 1 else None

            if size is not None and color is not None:
                variant = Variants.query.filter_by(item_id=product_id, size=size, color=color).first()
            else:
                variant = Variants.query.filter_by(item_id=product_id).first()

        if not variant:
            app.logger.warning('Variant not found for product %s (payload: %s)', product_id, it)
            continue

        existing = UserCart.query.filter_by(customer_id=current_user.id, item_id=product_id, variant_id=variant.id).first()
        if existing:
            existing.quantity = (existing.quantity or 0) + qty
        else:
            new_item = UserCart(
                customer_id=current_user.id,
                item_id=product_id,
                quantity=qty,
                variant_id=variant.id
            )
            db.session.add(new_item)

    try:
        db.session.commit()
    except Exception as e:
        app.logger.exception('Failed to commit synced cart: %s', e)
        db.session.rollback()
        return jsonify(success=False, message='Failed to synchronize cart'), 500

    return jsonify(success=True, message="Cart synchronized")

@app.route("/inc/<id>")
@login_required
def inc(id):
    cart_selected = db.session.get(UserCart,id)
    if cart_selected.customer_id != current_user.id:
        abort(403)

    cart_selected.quantity += 1
    db.session.commit()
    return redirect(url_for('cart'))

@app.route("/dec/<id>")
@login_required
def dec(id):
    cart_selected = db.session.get(UserCart, id)
    if cart_selected.customer_id != current_user.id:
        abort(403)

    if cart_selected.quantity == 1:
        return redirect(url_for('cart'))
    cart_selected.quantity -= 1
    db.session.commit()
    return redirect(url_for('cart'))

@app.route("/delete/<id>")
@login_required
def delete(id):
    cart_selected = db.session.get(UserCart, id)
    if cart_selected.customer_id != current_user.id:
        abort(403)

    db.session.delete(cart_selected)
    db.session.commit()

    return redirect(url_for('cart'))

def serialize_db_cart(user):
    def _variant_label(variant):
        if not variant:
            return ""
        size = getattr(variant, "size", None)
        color = getattr(variant, "color", None)
        if size and color:
            return f"{size} - {color}"
        if size:
            return str(size)
        if color:
            return str(color)
        return ""

    return [
        {
            "productId": item.item_id,
            "quantity": item.quantity,
            "variant_id": item.variant_id,
            "variant_label": _variant_label(item.variant),
            "name": item.user_item.name,
            "price": item.user_item.price,
            "image": item.user_item.img_url,
            "category": item.user_item.category,
        }
        for item in user.user_cart
    ]


@app.route("/checkout", methods=['GET','POST'])
def checkout():
    if not current_user.is_authenticated:
        return render_template('checkout.html', logged_in=False)

    user_cart = serialize_db_cart(current_user)
    if not user_cart:
        flash("Your cart is empty.")
        return redirect(url_for("cart"))
    return render_template("checkout.html",logged_in=True, server_cart=user_cart)


@app.route("/check_out", methods=['POST'])
def create_paystack_checkout_session():

    data = request.get_json() or {}

    email = data.get("email")
    first_name = data.get("first_name")
    last_name = data.get("last_name")
    address = data.get("address")
    phone = data.get("phone")
    state = data.get("state")
    country = data.get("country")


    if not email:
        return jsonify(success=False, message="Missing required fields"), 400

    total_amount_naira = 0
    verified_cart = []

    # 🔐 CASE 1: Logged-in user → Use DB cart only
    if current_user.is_authenticated:
        cart_items = UserCart.query.filter_by(
            customer_id=current_user.id
        ).all()

        if not cart_items:
            return jsonify(success=False, message="Cart empty"), 400

        for item in cart_items:
            product = item.user_item

            # recalculate price from DB
            total_amount_naira += product.price * item.quantity

            verified_cart.append({
                "productId": product.id,
                "name": product.name,
                "price": product.price,
                "quantity": item.quantity,
                "image": product.img_url,
                "variant_id": item.variant_id,
            })
    #GUEST USER CART - VERIFY EVERY PRODUCT FROM DB
    else:
        frontend_cart = data.get("cart", [])

        if not frontend_cart:
            return jsonify(success=False, message="Cart empty"), 400

        for item in frontend_cart:

            product_id = item.get("productId")
            quantity = int(item.get("quantity", 1))

            product = db.session.get(Item, product_id)

            if not product:
                return jsonify(success=False, message="Invalid product"), 400

            total_amount_naira += product.price * quantity

            verified_cart.append({
                "productId": product.id,
                "name": product.name,
                "price": product.price,
                "quantity": quantity,
                "image": product.img_url,
                "variant_id": item.get("variant_id")
            })

    purchase_id = f"purchase_{uuid.uuid4()}"
    callback_url = url_for('success', _external=True)

    payload = {
        "email":email,
        "amount":int(total_amount_naira * 100),
        "currency": "NGN",
        "channels": ["card", "bank_transfer", "bank", "ussd", "qr", "mobile_money"],
        "reference": purchase_id,
        "callback_url": callback_url,
        "metadata": {
            "purchase_id": purchase_id,
            "cart": verified_cart,
            "email": email,
            "amount": int(total_amount_naira*100),
            "first_name": first_name,
            "last_name": last_name,
            "address": address,
            "phone": phone,
            "state": state,
            "country":country,
            "user_id":current_user.id if current_user.is_authenticated else None
        },
        "label": f'Checkout for {purchase_id}'
    }

    response = requests.post(paystack_url, headers=headers, json=payload)
    result = response.json()

    if result["status"]:
        return jsonify(
        success=True,
            authorization_url=result["data"]["authorization_url"])
    else:
        return jsonify(success=False,
        message="Failed to initialize payment, please try again later."), 500


@app.route("/success", methods=['GET','POST'])
def success():
    reference = request.args.get("reference")

    # 1️⃣ Reference must exist
    if not reference:
        abort(400, description="Missing payment reference")

    # 2️⃣ Fetch order using payment reference
    order = Order.query.filter_by(reference=reference).first()

    # 3️⃣ If order does not exist → invalid access
    if not order:
        abort(404, description="Order not found")

    # 4️⃣ Optional: Protect order visibility
    # If order belongs to a logged-in user, ensure it's theirs
    if order.user_id:
        if not current_user.is_authenticated or current_user.id != order.user_id:
            abort(403)

    # 5️⃣ Format order date nicely
    formatted_date = order.created_at.strftime("%B %d, %Y at %I:%M %p")

    return render_template(
        "success.html",
        order=order,
        formatted_date=formatted_date
    )


@csrf.exempt
@app.route("/paystack-webhook", methods=["POST"])
def paystack_webhook():
    payload = request.get_data()
    signature = request.headers.get("x-paystack-signature")

    secret = paystack_key.encode('utf-8')
    hash_calculated = hmac.new(secret, payload, hashlib.sha512).hexdigest()
    # if hash_calculated == request.headers.get('x-paystack-signature'):
    #     webhook_post_data = request.get_json(request_body)
    #     print(webhook_post_data)
    if not hmac.compare_digest(hash_calculated, signature):
        return "", 400

    event = request.get_json()

    # if hmac.compare_digest(hash_calculated, signature):
    #     webhook_post_data = request.get_json()
        # print(webhook_post_data)
    if event['event'] == "charge.success":
        data = event["data"]
        metadata = data["metadata"]

        purchase_id = metadata["purchase_id"]
        user_cart = metadata["cart"]
        email = metadata["email"]
        amount = data["amount"] // 100
        phone = metadata["phone"]
        address = metadata["address"]
        country = metadata["country"]
        state = metadata["state"]
        user_id = metadata["user_id"]

        # Prevent duplicate orders
        existing = Order.query.filter_by(reference=purchase_id).first()
        if existing:
            return "", 200

        #create purchase history object in the dbModel
        order = Order(
            reference=purchase_id,
            email=email,
            amount=amount,
            phone=phone,
            address=address,
            country=country,
            state=state,
            user_id=user_id,
            status="success"
        )
        db.session.add(order)
        db.session.flush()

        for item in user_cart:
            order_item = OrderItem(
                order_id=order.id,
                item_name=item['name'],
                item_image=item['image'],
                price=item['price'],
                quantity=item['quantity'],
                item_id=item["productId"],
                variant_id=item["variant_id"]
            )
            db.session.add(order_item)
        db.session.commit()

        if user_id:
            UserCart.query.filter_by(customer_id=user_id).delete()
        db.session.commit()

        #send professional mail to user
        try:
            send_order_email(email,user_cart, amount,purchase_id)
        except Exception as e:
            app.logger.error(f"Email failed: {e}")
        try:
            notify_sales_team(email, amount,purchase_id)
        except Exception as e:
            app.logger.error(f"Email failed: {e}")

    return "", 200

# def save_order_to_db(purchase_id, email, user_cart, amount):


def send_order_email(email, cart, amount, purchase_id):
    msg = Message(
        subject="Your Order Was Successful 🎉",
        recipients=[email],
        sender="KaylaKiddies Store <no-reply@kaylakiddiesstore.com>"
    )

    msg.html = render_template(
        "emails/order_confirmation.html",
        cart=cart,
        amount=amount,
        purchase_id=purchase_id
    )

    mail.send(msg)

def notify_sales_team(email, amount, purchase_id):
    msg = Message(
        subject="🚨 New Order Received!",
        recipients=admin_email,
        sender="KaylaKiddies Store <no-reply@kaylakiddiesstore.com>"
    )

    msg.body = f"""
    New order just came in!

    Ref: {purchase_id}
    Amount: ₦{amount}
    Customer: {email}
    """

    mail.send(msg)

@app.route('/orders')
@login_required
def order_history():
    # orders = (
    #     Order.query
    #     .filter(Order.user_id == current_user.id)
    #     .order_by(Order.created_at.desc())
    #     .all()
    # )
    orders = current_user.orders
    return render_template('orders.html', orders=orders)

@app.route("/guest-orders", methods=["GET", "POST"])
def guest_orders():
    orders = None
    error = None

    if request.method == "POST":
        email = request.form.get("email")
        reference = request.form.get("reference")

        if not email:
            error = "Email is required."
        else:
            query = Order.query.filter(Order.email == email)

            if reference:
                query = query.filter(Order.reference == reference)

            orders = query.order_by(Order.created_at.desc()).all()

            if not orders:
                error = "No orders found."

    return render_template("guest_orders.html", orders=orders, error=error)

@app.route("/admin/orders")
@login_required
@admin_only
def admin_orders():

    orders = (
        Order.query
        .order_by(Order.created_at.desc())
        .all()
    )

    return render_template("admin_orders.html", orders=orders)

@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form.get('email')
        user = User.query.filter_by(email=email).first()

        if user:
            token = serializer.dumps(email, salt='password-reset-salt')

            reset_url = url_for('reset_password', token=token, _external=True)

            msg = Message(
                subject="Password Reset Request",
                sender="KaylaKiddies Store <no-reply@kaylakiddiesstore.com>",
                recipients=[email]
            )

            msg.body = f"""
Hi,

Click the link below to reset your password:

{reset_url}

If you didn’t request this, ignore this email.
"""

            mail.send(msg)

        flash("If that email exists, a reset link has been sent.", "info")
        return redirect(url_for('login'))

    return render_template('forgot_password.html')

@app.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    try:
        email = serializer.loads(token, salt='password-reset-salt', max_age=900)
    except:
        flash("Reset link expired or invalid.", "danger")
        return redirect(url_for('forgot_password'))

    if request.method == 'POST':
        password = request.form.get('password')
        confirm = request.form.get('confirm_password')

        if password != confirm:
            flash("Passwords do not match", "danger")
            return redirect(request.url)

        user = User.query.filter_by(email=email).first()

        if user:
            user.password = generate_password_hash(password, method='pbkdf2:sha256', salt_length=8)
            db.session.commit()

            flash("Password updated successfully. Please login.", "success")
            return redirect(url_for('login'))

    return render_template('reset_password.html')

if __name__ == "__main__":
    app.run(debug=False)