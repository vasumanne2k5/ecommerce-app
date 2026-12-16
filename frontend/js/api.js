const API_URL = "";   // same server as the page

// ---------- The wristband pocket ----------
function getToken() { return localStorage.getItem("token"); }
function saveToken(token) { localStorage.setItem("token", token); }
function isLoggedIn() { return getToken() !== null; }
function logout() {
  localStorage.removeItem("token");
  window.location.href = "index.html";
}

// ---------- Little helpers ----------
function formatPrice(amount) {
  return "₹" + Number(amount).toLocaleString("en-IN");
}

function escapeHtml(text) {
  return String(text ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

// A small pop-up message at the bottom of the screen
function showToast(text, isError = false) {
  const toast = document.createElement("div");
  toast.className = "toast" + (isError ? " error" : "");
  toast.textContent = text;
  document.body.appendChild(toast);
  setTimeout(() => toast.remove(), 2500);
}

// ---------- The phone call, with the wristband attached ----------
async function apiFetch(path, { method = "GET", json, form } = {}) {
  const headers = {};
  const token = getToken();
  if (token) headers["Authorization"] = "Bearer " + token;

  let body;
  if (json !== undefined) {              // send JSON (signup, cart...)
    headers["Content-Type"] = "application/json";
    body = JSON.stringify(json);
  }
  if (form) body = new URLSearchParams(form);   // send a form (login)

  const response = await fetch(API_URL + path, { method, headers, body });

  if (!response.ok) {
    if (response.status === 401 && token) localStorage.removeItem("token"); // wristband expired
    let message = "Something went wrong";
    try {
      const data = await response.json();
      message = typeof data.detail === "string" ? data.detail : data.detail?.[0]?.msg || message;
    } catch (e) { /* the answer wasn't JSON */ }
    const error = new Error(message);
    error.status = response.status;
    throw error;
  }
  if (response.status === 204) return null;
  return response.json();
}

// ---------- The menu bar changes if you're logged in ----------
function renderNav() {
  const nav = document.getElementById("nav");
  if (!nav) return;
  nav.innerHTML = isLoggedIn()
    ? `<a href="index.html">Shop</a><a href="cart.html">🛒 Cart</a><a href="#" id="logout-link">Logout</a>`
    : `<a href="index.html">Shop</a><a href="login.html">Login</a><a href="signup.html">Sign up</a>`;

  const logoutLink = document.getElementById("logout-link");
  if (logoutLink) {
    logoutLink.addEventListener("click", (event) => {
      event.preventDefault();
      logout();
    });
  }
}

renderNav();