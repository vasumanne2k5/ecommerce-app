const grid = document.getElementById("product-grid");
const statusText = document.getElementById("status");
const searchInput = document.getElementById("search");
const maxPriceInput = document.getElementById("max-price");

// Turn one toy into one card
function productCard(product) {
  const inStock = product.stock > 0;
  const image = product.image_url
    ? `<img src="${escapeHtml(product.image_url)}" alt="${escapeHtml(product.name)}">`
    : `<div class="no-image">🧸</div>`;

  return `
    <article class="card">
      ${image}
      <h3>${escapeHtml(product.name)}</h3>
      <p class="description">${escapeHtml(product.description)}</p>
      <p class="price">${formatPrice(product.price)}</p>
      <p class="stock ${inStock ? "" : "out"}">${inStock ? product.stock + " in stock" : "Out of stock"}</p>
      <button class="add-btn" data-id="${product.id}" ${inStock ? "" : "disabled"}>Add to cart</button>
    </article>`;
}

// Phone the shopkeeper and fill the shelves
async function loadProducts() {
  const params = new URLSearchParams();
  const search = searchInput.value.trim();
  const maxPrice = maxPriceInput.value;
  if (search) params.set("search", search);
  if (maxPrice) params.set("max_price", maxPrice);

  statusText.textContent = "Loading toys...";
  try {
    const products = await apiFetch(`/products?${params}`);
    grid.innerHTML = products.map(productCard).join("");
    statusText.textContent = products.length
      ? `${products.length} toys found`
      : "No toys found. Try another search!";
  } catch (error) {
    statusText.textContent = "Oops! Could not load toys. Is the shop server running?";
    console.error(error);
  }
}



document.getElementById("filter-form").addEventListener("submit", (event) => {
  event.preventDefault();
  loadProducts();
});

// One listener on the whole shelf catches clicks on any "Add to cart" button
grid.addEventListener("click", async (event) => {
  const button = event.target.closest(".add-btn");
  if (!button) return;

  if (!isLoggedIn()) {                      // no wristband? go and log in
    window.location.href = "login.html";
    return;
  }

  button.disabled = true;
  try {
    await apiFetch("/cart/items", {
      method: "POST",
      json: { product_id: Number(button.dataset.id), quantity: 1 },
    });
    showToast("Added to cart! 🛒");
  } catch (error) {
    if (error.status === 401) {
      window.location.href = "login.html";
      return;
    }
    showToast(error.message, true);          // e.g. "Only 3 in stock"
  } finally {
    button.disabled = false;
  }
});

loadProducts();