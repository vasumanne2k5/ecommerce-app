const content = document.getElementById("cart-content");

// No wristband? Go and log in first.
if (!isLoggedIn()) {
  window.location.href = "login.html";
}

function handleError(error) {
  if (error.status === 401) {
    window.location.href = "login.html";
  } else {
    showToast(error.message, true);
  }
}

// Draw the basket
function renderCart(cart) {
  if (cart.items.length === 0) {
    content.innerHTML = `<p>Your cart is empty. <a href="index.html">Go find some toys!</a></p>`;
    return;
  }

  const rows = cart.items.map((item) => `
    <tr>
      <td>${escapeHtml(item.product.name)}</td>
      <td>${formatPrice(item.product.price)}</td>
      <td>
        <button class="qty-btn" data-action="minus" data-id="${item.id}" data-qty="${item.quantity}" ${item.quantity <= 1 ? "disabled" : ""}>−</button>
        <span class="qty">${item.quantity}</span>
        <button class="qty-btn" data-action="plus" data-id="${item.id}" data-qty="${item.quantity}">+</button>
      </td>
      <td>${formatPrice(item.product.price * item.quantity)}</td>
      <td><button class="remove-btn" data-action="remove" data-id="${item.id}" title="Remove">✕</button></td>
    </tr>`).join("");

  content.innerHTML = `
    <table class="cart-table">
      <thead>
        <tr><th>Toy</th><th>Price</th><th>Quantity</th><th>Subtotal</th><th></th></tr>
      </thead>
      <tbody>${rows}</tbody>
      <tfoot>
        <tr><td colspan="3">Total</td><td colspan="2"><strong>${formatPrice(cart.total)}</strong></td></tr>
      </tfoot>
    </table>
    <button id="checkout-btn" class="primary-btn">Place order</button>`;
}

// Change the basket, then draw the new basket the server sends back
async function changeCart(path, method, json) {
  const cart = await apiFetch(path, { method, json });
  renderCart(cart);
}

// Walk to the counter
async function checkout() {
  const order = await apiFetch("/orders/checkout", { method: "POST" });
  content.innerHTML = `
    <div class="success-box">
      <h3>🎉 Order #${order.id} placed!</h3>
      <p>Total: <strong>${formatPrice(order.total)}</strong></p>
      <p>Status: ${escapeHtml(order.status)}. Online payment is coming soon!</p>
      <a href="index.html">Keep shopping</a>
    </div>`;
}

// One listener for every button on the page
content.addEventListener("click", async (event) => {
  const button = event.target.closest("button");
  if (!button || button.disabled) return;

  const id = button.dataset.id;
  const quantity = Number(button.dataset.qty);

  try {
    if (button.dataset.action === "plus") {
      await changeCart(`/cart/items/${id}`, "PATCH", { quantity: quantity + 1 });
    } else if (button.dataset.action === "minus") {
      await changeCart(`/cart/items/${id}`, "PATCH", { quantity: quantity - 1 });
    } else if (button.dataset.action === "remove") {
      await changeCart(`/cart/items/${id}`, "DELETE");
    } else if (button.id === "checkout-btn") {
      button.disabled = true;
      await checkout();
    }
  } catch (error) {
    handleError(error);
    const checkoutButton = document.getElementById("checkout-btn");
    if (checkoutButton) checkoutButton.disabled = false;
  }
});

// Load the basket when the page opens
apiFetch("/cart").then(renderCart).catch(handleError);