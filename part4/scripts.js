const API_BASE_URL = "http://127.0.0.1:5000/api/v1";

function getCookie(name) {
    const match = document.cookie
        .split("; ")
        .find((row) => row.startsWith(`${encodeURIComponent(name)}=`));
    return match ? decodeURIComponent(match.split("=").slice(1).join("=")) : null;
}

function setCookie(name, value, days = 1) {
    const maxAge = days * 86400;
    document.cookie = `${encodeURIComponent(name)}=${encodeURIComponent(value)}; path=/; max-age=${maxAge}; SameSite=Lax`;
}

function getQueryParam(key) {
    return new URLSearchParams(window.location.search).get(key);
}

function updateAuthUI() {
    const token = getCookie("access_token");
    const loginLink = document.getElementById("login-link");
    if (loginLink) {
        loginLink.style.display = token ? "none" : "inline-block";
    }
    return token;
}

async function loginUser(email, password) {
    const response = await fetch(`${API_BASE_URL}/auth/login`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify({ email, password }),
    });

    const payload = await response.json().catch(() => ({}));
    if (!response.ok) {
        const message = payload.message || payload.error || response.statusText || "Login failed";
        throw new Error(message);
    }

    const token = payload.access_token || payload.token;
    if (!token) {
        throw new Error("Authentication token missing from response");
    }

    setCookie("access_token", token, 1);
    return token;
}

document.addEventListener("DOMContentLoaded", () => {
    updateAuthUI();

    const loginForm = document.getElementById("login-form");
    if (loginForm) {
        const errorEl = document.getElementById("login-error");
        const submitBtn = loginForm.querySelector('button[type="submit"]');

        loginForm.addEventListener("submit", async (event) => {
            event.preventDefault();
            if (errorEl) {
                errorEl.textContent = "";
            }

            const email = document.getElementById("email").value.trim();
            const password = document.getElementById("password").value;

            if (submitBtn) {
                submitBtn.disabled = true;
            }

            try {
                await loginUser(email, password);
                window.location.href = "index.html";
            } catch (err) {
                if (errorEl) {
                    errorEl.textContent = `Login failed: ${err.message}`;
                }
            } finally {
                if (submitBtn) {
                    submitBtn.disabled = false;
                }
            }
        });
    }
});
