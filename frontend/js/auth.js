const signupForm = document.getElementById("signup-form");
const loginForm = document.getElementById("login-form");
const message = document.getElementById("message");

function showMessage(text, isError = true) {
  message.textContent = text;
  message.className = "message " + (isError ? "error" : "success");
}

// Show the guard my email + password, and keep the wristband he gives me
async function logIn(email, password) {
  const data = await apiFetch("/auth/login", {
    method: "POST",
    form: { username: email, password: password },   // the server calls the email "username"
  });
  saveToken(data.access_token);
}

if (signupForm) {
  signupForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const name = document.getElementById("name").value.trim();
    const email = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value;

    showMessage("Creating your account...", false);
    try {
      await apiFetch("/auth/signup", { method: "POST", json: { name, email, password } });
      await logIn(email, password);          // log in straight away
      window.location.href = "index.html";
    } catch (error) {
      showMessage(error.message);
    }
  });
}

if (loginForm) {
  loginForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const email = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value;

    showMessage("Checking...", false);
    try {
      await logIn(email, password);
      window.location.href = "index.html";
    } catch (error) {
      showMessage(error.message);
    }
  });
}