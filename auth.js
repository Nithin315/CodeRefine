const backend = "http://127.0.0.1:8000";

// Status element helper
function setStatus(message, success = false) {
  const status = document.getElementById("status");
  status.textContent = message;
  status.className = success
    ? "text-green-500 text-sm mt-4 text-center"
    : "text-red-500 text-sm mt-4 text-center";
}

// -------------------------
// Google OAuth
// -------------------------
function googleAuth() {
  window.location.href = backend + "/auth/google/login";
}


// -------------------------
// Email Login
// -------------------------
async function emailLogin() {
  const email = document.getElementById("loginEmail").value;
  const password = document.getElementById("loginPassword").value;

  const res = await fetch(backend + "/auth/email/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password })
  });

  const data = await res.json();

  if (data.error) {
    setStatus("❌ " + data.error);
    return;
  }

  // ✅ STORE EMAIL HERE
  localStorage.setItem("userEmail", email);

  setStatus("✅ Login successful!", true);

  setTimeout(() => {
    window.location.href = "dashboard.html";
  }, 1000);
}

// -------------------------
// Email Signup
// -------------------------
async function emailSignup() {
  const name = document.getElementById("signupName").value;
  const email = document.getElementById("signupEmail").value;
  const password = document.getElementById("signupPassword").value;

  const res = await fetch(backend + "/auth/email/signup", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name, email, password })
  });

  const data = await res.json();

  if (data.error) {
    setStatus("❌ " + data.error);
    return;
  }

  setStatus("✅ Signup successful!", true);
  setTimeout(() => {
    window.location.href = "index.html";
  }, 1000);
}

// -------------------------
// GitHub OAuth
// -------------------------
function githubAuth() {
  window.location.href = backend + "/auth/github/login";
}

async function metamaskAuth() {
  try {
    if (typeof window.ethereum === "undefined") {
      alert("MetaMask is not installed.");
      return;
    }

    const accounts = await window.ethereum.request({
      method: "eth_requestAccounts"
    });

    if (!accounts || accounts.length === 0) {
      setStatus("No wallet account returned.");
      return;
    }

    // ✅ STORE WALLET
    localStorage.setItem("walletAddress", accounts[0]);

    setStatus("🦊 Wallet Connected: " + accounts[0], true);

    setTimeout(() => {
      window.location.href = "dashboard.html";
    }, 1200);

  } catch (error) {
    console.error(error);
    setStatus("MetaMask connection failed.");
  }
}
