/* =========================
   NAVBAR SCROLL EFFECT
========================= */
window.addEventListener('DOMContentLoaded', () => {
    let scrollPos = 0;
    const mainNav = document.getElementById('mainNav');
    if (!mainNav) return;

    const headerHeight = mainNav.offsetHeight;
    const body = document.body;

    window.addEventListener('scroll', function() {
        const currentTop = document.body.getBoundingClientRect().top * -1;

        if (currentTop < scrollPos) {
            if (currentTop > 0 && mainNav.classList.contains('is-fixed')) {
                mainNav.classList.add('is-visible');
            } else {
                mainNav.classList.remove('is-visible', 'is-fixed');
                body.style.paddingTop = "0px";
            }
        } else {
            mainNav.classList.remove('is-visible');
            if (currentTop > headerHeight && !mainNav.classList.contains('is-fixed')) {
                mainNav.classList.add('is-fixed');
                body.style.paddingTop = headerHeight + "px";
            }
        }

        scrollPos = currentTop;
    });
});


/* =========================
   CART STORAGE
========================= */
function getCart() {
    try {
        return JSON.parse(localStorage.getItem('cart')) || [];
    } catch (e) {
        console.error("Cart parse error:", e);
        return [];
    }
}

function saveCart(cart) {
    localStorage.setItem('cart', JSON.stringify(cart));
    updateCartBadge(cart);
}

function formatCurrency(amount) {
    return "₦" + Number(amount).toLocaleString();
}


/* =========================
   ADD TO CART
========================= */
function handleAddToCart(productId, productName, productImg, productCat, productPrice) {

    const variantSelect = document.getElementById('variantSelect');
    const quantityInput = document.getElementById('inputQuantity');

    if (!variantSelect) return;

    const variantValue = variantSelect.value;
    const quantity = parseInt(quantityInput?.value) || 1;

    if (!variantValue) {
        alert("Please select a size/color first.");
        return;
    }

    addItemToCart(productId, productName, productImg, productCat, quantity, productPrice);
}

function addItemToCart(productId, productName, productImg, productCat, quantity, productPrice) {

    let cart = getCart();

    const selectEl = document.getElementById('variantSelect');
    const selected = selectEl?.selectedOptions[0];

    let variantId = selected && /^\d+$/.test(selected.value)
        ? Number(selected.value)
        : null;

    let variantLabel = selected?.textContent.trim() || "";

    let existing = cart.find(item =>
        item.productId === productId &&
        Number(item.variant_id) === Number(variantId)
    );

    if (existing) {
        existing.quantity += quantity;
        alert("Item added to Cart!");

    } else {
        cart.push({
            productId,
            quantity,
            variant_id: variantId,
            variant_label: variantLabel,
            name: productName,
            image: productImg,
            category: productCat,
            price: productPrice
        });
        alert("Item added to Cart!");

    }

    saveCart(cart);
}

/* =========================
   DISPLAY CART
========================= */
function displayCartItems(cart) {

    const container = document.getElementById('cartItems');
    if (!container) return;

    container.innerHTML = "";

    if (cart.length === 0) {
        container.innerHTML = "<p>Your cart is empty</p>";
        return;
    }

    cart.forEach(item => {

        container.innerHTML += `
        <div class="row mb-3 cart-row">

            <div class="col-md-3">
                <img src="/static/assets/img/${item.image}"
                     class="img-fluid rounded"
                     style="object-fit:cover;">
            </div>

            <div class="col-md-5">
                <h5>${escapeHtml(item.name)}</h5>
                <p class="text-muted">Category: ${escapeHtml(item.category)}</p>
                <p class="text-muted">Variant: ${escapeHtml(item.variant_label)}</p>
            </div>

            <div class="col-md-2">
                <div class="input-group">
                    <button class="btn btn-outline-secondary btn-sm change-qty"
                        data-op="dec"
                        data-id="${item.productId}"
                        data-variant="${item.variant_id || ''}">-</button>

                    <input type="text"
                           class="form-control form-control-sm text-center quantity-input"
                           value="${item.quantity}">

                    <button class="btn btn-outline-secondary btn-sm change-qty"
                        data-op="inc"
                        data-id="${item.productId}"
                        data-variant="${item.variant_id || ''}">+</button>
                </div>
            </div>

            <div class="col-md-2 text-end">
                <p class="fw-bold">${formatCurrency(item.price)}</p>
                <button class="btn btn-sm btn-outline-danger remove-item"
                    data-id="${item.productId}"
                    data-variant="${item.variant_id || ''}">
                    Remove
                </button>
            </div>

        </div>
        <hr>
        `;
    });

    wireCartEvents();
}

function wireCartEvents() {

    document.querySelectorAll('.change-qty').forEach(btn => {
        btn.addEventListener('click', () => {
            const id = Number(btn.dataset.id);
            const variantId = btn.dataset.variant ? Number(btn.dataset.variant) : null;
            const delta = btn.dataset.op === "inc" ? 1 : -1;
            changeQuantityBy(id, variantId, delta);
        });
    });

    document.querySelectorAll('.remove-item').forEach(btn => {
        btn.addEventListener('click', () => {
            const id = Number(btn.dataset.id);
            const variantId = btn.dataset.variant ? Number(btn.dataset.variant) : null;
            removeItem(id, variantId);
        });
    });
}


/* =========================
   CART MUTATION
========================= */
function changeQuantityBy(productId, variantId, delta) {
    let cart = getCart();

    let item = cart.find(i =>
        i.productId === productId &&
        Number(i.variant_id) === Number(variantId)
    );

    if (!item) return;

    item.quantity = Math.max(1, item.quantity + delta);

    saveCart(cart);
    displayCartItems(cart);
}

function setQuantity(productId, variantId, qty) {
    let cart = getCart();
    let it = null;
    if (variantId !== null) {
        it = cart.find(i => i.productId === Number(productId) && Number(i.variant_id) === Number(variantId));
    }
    else {
        it = cart.find(i => i.productId === Number(productId) && i.variant_label === undefined ? false : true);
//        it = cart.find(i => i.productId === Number(productId) && Number(i.variant_id) === Number(variantId));
    }
    if (!it) return;
    it.quantity = Math.max(1, Number(qty));
    saveCart(cart);
    displayCartItems(cart);
}

function removeItem(productId, variantId) {
    let cart = getCart();

    cart = cart.filter(i =>
        !(i.productId === productId &&
          Number(i.variant_id) === Number(variantId))
    );

    saveCart(cart);
    displayCartItems(cart);
}


/* =========================
   BADGE
========================= */
function updateCartBadge(cart) {
    const badge = document.querySelector('.cart-badge-js');
    if (!badge) return;

    let count = 0;

    for (let key in cart) {
        count += cart[key].quantity;
    }
    badge.textContent = count;
}


/* =========================
   SYNC CART
========================= */
async function syncCart(){

    const cart = getCart();
    if (!cart.length) return;

    try {
        const res = await fetch('/sync_cart', {
            method: "POST",
            headers: { "Content-Type":"application/json" },
            credentials: 'same-origin',
            body: JSON.stringify({ items: cart })
        });

        if (!res.ok) return;

        const data = await res.json();
        if (data.success) {
            localStorage.removeItem('cart');
            updateCartBadge([]);
        }

    } catch (err) {
        console.error("Sync error:", err);
    }
}


/* =========================
   CHECKOUT
========================= */
async function sendForm(cart){
    const form = document.getElementById("checkoutForm");
    const formData = new FormData(form);
    const total = cart.reduce((sum, item) => sum + (item.quantity * item.price), 0);

    if (!cart || cart.length === 0) {
        alert("Your cart is empty");
        return;
    }
    // read token from hidden input
    const csrfTokenEl = document.getElementById('csrf_token');
    const csrfToken = csrfTokenEl ? csrfTokenEl.value : null;

    try {
        const res = await fetch('/check_out',{
            method: "POST",
            headers: {"Content-Type":"application/json",
            ...(csrfToken ? {"X-CSRFToken": csrfToken} : {})
            },
            credentials: 'same-origin',
            body:JSON.stringify({
                first_name: formData.get("firstName"),
                last_name: formData.get("lastName"),
                email: formData.get("email"),
                address: formData.get("address"),
                country: formData.get("country"),
                phone: formData.get("phone"),
                state: formData.get("state"),
                cart: cart,
                amount: total,
            })
        });

        // if the server still returns non-JSON (HTML error), avoid throwing here
        const text = await res.text();
        try {
            const data = JSON.parse(text);
            if (data.success) {
                window.location.href = data.authorization_url;
            } else {
                alert(data.message || "Payment failed");
            }
        } catch (e) {
            console.error('Expected JSON but got:', text);
            alert('Server returned an error. Check server logs.');
        }
    }
    catch (err) {
        console.error('Checkout error', err);
        alert("Something went wrong")
    }
}

/* =========================
   XSS PROTECTION
========================= */
function escapeHtml(str) {
    if (!str) return '';
    return String(str).replace(/[&<>"']/g, m =>
        ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m])
    );
}

/* =========================
   small escape helpers to avoid XSS when inserting text
========================= */
function escapeAttr(str) {
  return escapeHtml(str).replace(/"/g, '&quot;');
}

/* =========================
   CART SUMMARY
========================= */
function sumCart(cart){
    let container = document.getElementById('summary');
    container.innerHTML = "";

    if (cart.length === 0) {
//        container.innerHTML = "<p>Your cart is empty</p>";
        return;
    }

    const total = (cart).reduce((sum, item) => sum + (item.quantity * item.price), 0);
    container.innerHTML += `
        <div class="card-body">
                    <h5 class="card-title mb-4">Order Summary</h5>
                    <div class="d-flex justify-content-between mb-3">
                        <span>Subtotal</span>

                        <span>${formatCurrency(total)}</span>
                    </div>

                    <hr>
                    <div class="d-flex justify-content-between mb-4">
                        <strong>Total</strong>
                        <strong>${formatCurrency(total)}</strong>
                    </div>
                    <a href="/checkout" class="btn btn-primary w-100" >Proceed to Checkout</a>
                </div>
    `;
}
/* =========================
   CHECKOUT DISPLAY
========================= */
function checkoutDisplay(cart){
    let container = document.getElementById("endSummary");
    const total = (cart).reduce((sum, item) => sum + (item.quantity * item.price), 0);

    container.innerHTML = "";
    cart.forEach(item => {
    container.innerHTML += `
        <li class="list-group-item d-flex justify-content-between lh-sm">
            <div class="d-flex align-items-center">
                <img src="../static/assets/img/${item.image}"
                    class="rounded me-2"
                    style="width: 50px; height: 50px; object-fit: cover;">

                <div>
                    <h6 class="my-0">${item.name}</h6>
                </div>
            </div>
                  <span class="text-body-secondary">${formatCurrency(item.price)}</span>
    `;
    });
    container.innerHTML += `
        <div class="card-body">
            <h5 class="card-title mb-4">Order Summary</h5>
            <div class="d-flex justify-content-between mb-3">
                <span>Subtotal</span>

                <span>${total}</span>
            </div>

            <hr>
            <div class="d-flex justify-content-between mb-4">
                <strong>Total</strong>
                <strong>${total}</strong>
            </div>

        </div>
    `;

}
