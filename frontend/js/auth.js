// ---- Signup page ----
function initSignupForm() {
  const form = document.getElementById("signup-form");
  if (!form) return;

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    clearFieldErrors(form);

    const fullName = form.fullName.value.trim();
    const email = form.email.value.trim();
    const password = form.password.value;
    const confirmPassword = form.confirmPassword.value;

    let valid = true;
    if (fullName.length < 3) { setFieldError(form.fullName, "Enter your full name (at least 3 characters)."); valid = false; }
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) { setFieldError(form.email, "Enter a valid email address."); valid = false; }
    if (password.length < 8) { setFieldError(form.password, "Password needs at least 8 characters."); valid = false; }
    if (password !== confirmPassword) { setFieldError(form.confirmPassword, "Passwords don't match."); valid = false; }
    if (!valid) return;

    const submitBtn = form.querySelector("button[type=submit]");
    setLoading(submitBtn, true);
    try {
      await Api.register({ full_name: fullName, email, password });
      toast("Account created. Signing you in...", "success");
      await performLogin(email, password);
      window.location.href = "subscription.html";
    } catch (err) {
      toast(err.message, "error");
    } finally {
      setLoading(submitBtn, false);
    }
  });
}

// ---- Login page ----
function initLoginForm() {
  const form = document.getElementById("login-form");
  if (!form) return;

  if (new URLSearchParams(location.search).get("expired")) {
    toast("Your session expired. Please sign in again.", "error");
  }

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    clearFieldErrors(form);

    const email = form.email.value.trim();
    const password = form.password.value;
    let valid = true;
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) { setFieldError(form.email, "Enter a valid email address."); valid = false; }
    if (!password) { setFieldError(form.password, "Password is required."); valid = false; }
    if (!valid) return;

    const submitBtn = form.querySelector("button[type=submit]");
    setLoading(submitBtn, true);
    try {
      await performLogin(email, password);
      console.log("redirect to dashboard");
      window.location.href = "dashboard.html";
    } catch (err) {
      toast(err.message, "error");
    } finally {
      setLoading(submitBtn, false);
    }
  });
}

/** Shared login sequence: token -> user profile -> ensure API key exists. */
async function performLogin(email, password) {
  const tokenRes = await Api.login(email, password);
  Store.accessToken = tokenRes.access_token;
  Store.refreshToken = tokenRes.refresh_token;

  const user = await Api.me();
  Store.user = user;

  try {
    const keyRes = await Api.getMyApiKey();
    Store.apiKey = keyRes.api_key;
  } catch (_) {
    const genRes = await Api.generateApiKey();
    Store.apiKey = genRes.api_key;
  }
}

// ---- Shared form helpers ----
function setFieldError(input, message) {
  input.classList.add("invalid");
  const small = input.closest(".field")?.querySelector(".field-error");
  if (small) small.textContent = message;
}
function clearFieldErrors(form) {
  form.querySelectorAll(".invalid").forEach(el => el.classList.remove("invalid"));
  form.querySelectorAll(".field-error").forEach(el => el.textContent = "");
}
function setLoading(btn, isLoading) {
  if (!btn) return;
  btn.disabled = isLoading;
  btn.dataset.label = btn.dataset.label || btn.textContent;
  btn.textContent = isLoading ? "Please wait..." : btn.dataset.label;
}

document.addEventListener("DOMContentLoaded", () => {
  initSignupForm();
  initLoginForm();
});
