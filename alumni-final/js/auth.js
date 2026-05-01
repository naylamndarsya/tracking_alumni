// ═══════════════════════════════════════════════════
// AUTH
// ═══════════════════════════════════════════════════
async function doLogin() {
  const email = document.getElementById("email").value.trim();
  const pass  = document.getElementById("password").value;
  const btn   = document.getElementById("loginBtn");
  const msg   = document.getElementById("authMsg");
  if (!email || !pass) { showMsg(msg, "Email dan password wajib diisi.", "err"); return; }
  btn.disabled = true; btn.textContent = "Memproses…";
  const { error } = await sb.auth.signInWithPassword({ email, password: pass });
  if (error) {
    showMsg(msg, "Login gagal: " + error.message, "err");
    btn.disabled = false; btn.textContent = "Masuk →";
  } else {
    window.location.href = "dashboard.html";
  }
}

async function doRegister() {
  const email = document.getElementById("email").value.trim();
  const pass  = document.getElementById("password").value;
  const msg   = document.getElementById("authMsg");
  if (!email || !pass) { showMsg(msg, "Email dan password wajib diisi.", "err"); return; }
  const { error } = await sb.auth.signUp({ email, password: pass });
  error ? showMsg(msg, "Gagal: " + error.message, "err")
        : showMsg(msg, "✅ Berhasil! Silakan login.", "ok");
}

async function doLogout() {
  await sb.auth.signOut();
  window.location.href = "index.html";
}

function showMsg(el, text, type) {
  if (!el) return;
  el.textContent = text;
  el.style.display = "block";
  el.className = "auth-msg " + (type === "ok" ? "auth-ok" : "auth-err");
}
