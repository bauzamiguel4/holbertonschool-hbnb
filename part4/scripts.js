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

document.addEventListener("DOMContentLoaded", () => {
    updateAuthUI();
});
