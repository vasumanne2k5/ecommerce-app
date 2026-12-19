const PAGE_SIZE = 12;

const grid = document.getElementById("product-grid");
const statusText = document.getElementById("status");
const searchInput = document.getElementById("search");
const maxPriceInput = document.getElementById("max-price");
const sortSelect = document.getElementById("sort");
const loadMoreButton = document.getElementById("load-more");
const categoryBar = document.getElementById("category-bar");

let selectedCategory = "";   // "" means all aisles
let skip = 0;                // how many products we've already shown

// Turn one product into one card
function productCard(product) {
  return `
    <article class="card">
      <a class="card-link" href="product.html?id=${product.id}">
        ${productImage(product)}
        <p class="brand">${escapeHtml(product.brand || product.category)}</p>
        <h3>${escapeHtml(product.name)}</h3>
      </a>
      <p class="description">${escapeHtml(product.description)}</p>
      <p class="price">${formatPrice(product.price)}</p>
      <p class="stock ${stockClass(product.stock)}">${stockLabel(product.stock)}</p>
      <button class="add-btn" data-id="${product.id}" ${product.stock > 0 ? "" : "disabled"}>Add to cart</button>
    </article>`;
}

// Fetch products. reset=true starts over, reset=false adds the next page.
async function loadProducts(reset = true) {
  if (reset) {
    skip = 0;
    grid.innerHTML = "";
  }

  const params = new URLSearchParams({ sort: sortSelect.value, skip: skip, limit: PAGE_SIZE });
  const search = searchInput.value.trim();
  if (search) params.set("search", search);
  if (maxPriceInput.value) params.set("max_price", maxPriceInput.value);
  if (selectedCategory) params.set("category", selectedCategory);

  statusText.textContent = "Loading...";
  loadMoreButton.hidden = true;
  try {
    const products = await apiFetch(`/products?${params}`);
    grid.insertAdjacentHTML("beforeend", products.map(productCard).join(""));
    skip += products.length;

    const shown = grid.children.length;
    statusText.textContent = shown ? `Showing ${shown} products` : "No products found. Try another search!";
    loadMoreButton.hidden = products.length < PAGE_SIZE;   // fewer than a full page = the end
  } catch (error) {
    statusText.textContent = "Oops! Could not load products. Is the shop server running?";
    console.error(error);
  }
}

// Draw the aisle buttons
async function loadCategories() {
  try {
    const categories = await apiFetch("/products/categories");
    const total = categories.reduce((sum, c) => sum + c.count, 0);
    const chips = [
      { name: "", label: "All", count: total },
      ...categories.map((c) => ({ name: c.name, label: `${categoryIcon(c.name)} ${c.name}`, count: c.count })),
    ];
    categoryBar.innerHTML = chips.map((chip) => `
      <button type="button" class="chip ${chip.name === selectedCategory ? "active" : ""}" data-category="${escapeHtml(chip.name)}">
        ${escapeHtml(chip.label)} <span>${chip.count}</span>
      </button>`).join("");
  } catch (error) {
    console.error(error);
  }
}

// ----- Events -----
categoryBar.addEventListener("click", (event) => {
  const chip = event.target.closest(".chip");
  if (!chip) return;
  selectedCategory = chip.dataset.category;
  categoryBar.querySelectorAll(".chip").forEach((c) => c.classList.toggle("active", c === chip));
  loadProducts(true);
});

document.getElementById("filter-form").addEventListener("submit", (event) => {
  event.preventDefault();
  loadProducts(true);
});

sortSelect.addEventListener("change", () => loadProducts(true));
loadMoreButton.addEventListener("click", () => loadProducts(false));

// One listener on the whole shelf catches clicks on any "Add to cart" button
grid.addEventListener("click", async (event) => {
  const button = event.target.closest(".add-btn");
  if (!button) return;

  if (!isLoggedIn()) {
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
    showToast(error.message, true);
  } finally {
    button.disabled = false;
  }
});

// ----- Start -----
loadCategories();
loadProducts(true);