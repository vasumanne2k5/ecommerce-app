const detail = document.getElementById("product-detail");

// The address looks like product.html?id=5, so we read the "5"
const productId = new URLSearchParams(window.location.search).get("id");

function renderProduct(product) {
  const inStock = product.stock > 0;
  const subtitle = [product.brand, product.category].filter(Boolean).map(escapeHtml).join(" · ");
  document.title = `${product.name} - ${SHOP_NAME}`;

  detail.innerHTML = `
    <div class="detail">
      <div class="detail-image">${productImage(product, true)}</div>
      <div class="detail-info">
        <p class="brand">${subtitle}</p>
        <h2>${escapeHtml(product.name)}</h2>
        <p class="price big-price">${formatPrice(product.price)}</p>
        <p class="stock ${stockClass(product.stock)}">${stockLabel(product.stock)}</p>
        <p>${escapeHtml(product.description)}</p>
        <div class="qty-picker">
          <label for="qty">Quantity</label>
          <input id="qty" type="number" min="1" max="${Math.max(product.stock, 1)}" value="1" ${inStock ? "" : "disabled"}>
        </div>
        <button id="add-to-cart" class="primary-btn" ${inStock ? "" : "disabled"}>Add to cart</button>
      </div>
    </div>`;

  document.getElementById("add-to-cart").addEventListener("click", () => addToCart(product));
}

async function addToCart(product) {
  if (!isLoggedIn()) {
    window.location.href = "login.html";
    return;
  }
  const quantity = Number(document.getElementById("qty").value) || 1;
  const button = document.getElementById("add-to-cart");
  button.disabled = true;
  try {
    await apiFetch("/cart/items", { method: "POST", json: { product_id: product.id, quantity } });
    showToast(`Added ${quantity} to cart! 🛒`);
  } catch (error) {
    if (error.status === 401) {
      window.location.href = "login.html";
      return;
    }
    showToast(error.message, true);
  } finally {
    button.disabled = false;
  }
}

if (!productId) {
  detail.innerHTML = "<p>No product selected.</p>";
} else {
  apiFetch(`/products/${encodeURIComponent(productId)}`)
    .then(renderProduct)
    .catch((error) => {
      detail.innerHTML = error.status === 404
        ? "<p>Sorry, we couldn't find that product.</p>"
        : "<p>Oops! Could not load this product.</p>";
    });
}