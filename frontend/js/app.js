const API_URL = "";   // same server as the page; change this if the API moves

const grid = document.getElementById("product-grid");
const statusText = document.getElementById("status");
const searchInput = document.getElementById("search");
const maxPriceInput = document.getElementById("max-price");

// 1299 -> ₹1,299
function formatPrice(amount) {
  return "₹" + Number(amount).toLocaleString("en-IN");
}

// Make text safe to put on the page (blocks sneaky <script> tricks)
function escapeHtml(text) {
  return String(text ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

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
    const response = await fetch(`${API_URL}/products?${params}`);
    if (!response.ok) throw new Error("Server said " + response.status);
    const products = await response.json();

    grid.innerHTML = products.map(productCard).join("");
    statusText.textContent = products.length
      ? `${products.length} toys found`
      : "No toys found. Try another search!";
  } catch (error) {
    statusText.textContent = "Oops! Could not load toys. Is the shop server running?";
    console.error(error);
  }
}

// When the form is submitted (button click OR pressing Enter), search!
document.getElementById("filter-form").addEventListener("submit", (event) => {
  event.preventDefault();   // stop the browser from reloading the page
  loadProducts();
});

loadProducts();   // run once when the page opens