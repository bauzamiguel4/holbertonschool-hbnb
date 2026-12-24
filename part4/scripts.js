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

function escapeHTML(value) {
    return String(value ?? "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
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

async function fetchPlaces(token) {
    const headers = {};
    if (token) {
        headers.Authorization = `Bearer ${token}`;
    }

    const response = await fetch(`${API_BASE_URL}/places/`, {
        method: "GET",
        headers,
    });

    if (!response.ok) {
        throw new Error(`Failed to fetch places (${response.status})`);
    }

    const data = await response.json();
    return Array.isArray(data) ? data : (data.places || []);
}

function displayPlaces(places) {
    const placesList = document.getElementById("places-list");
    if (!placesList) {
        return;
    }

    placesList.innerHTML = "";
    if (!places.length) {
        placesList.innerHTML = "<p>No places available.</p>";
        return;
    }

    for (const place of places) {
        const card = document.createElement("article");
        card.className = "place-card";
        const price = Number(place.price ?? place.price_by_night ?? 0);
        card.dataset.price = String(price);

        const title = escapeHTML(place.title || place.name || "Untitled Place");
        const description = escapeHTML(place.description || "");
        const locationText = place.latitude !== undefined && place.longitude !== undefined
            ? `${escapeHTML(place.latitude)}, ${escapeHTML(place.longitude)}`
            : "";

        card.innerHTML = `
            <h2>${title}</h2>
            <p><strong>Price per night:</strong> $${escapeHTML(price.toFixed(2))}</p>
            ${description ? `<p>${description}</p>` : ""}
            ${locationText ? `<p><strong>Location:</strong> ${locationText}</p>` : ""}
            <a class="details-button" href="place.html?id=${encodeURIComponent(place.id)}">View Details</a>
        `;

        placesList.appendChild(card);
    }
}

function applyPriceFilter(maxPriceValue) {
    const cards = document.querySelectorAll("#places-list .place-card");
    const limit = maxPriceValue === "all" ? Infinity : Number(maxPriceValue);

    for (const card of cards) {
        const cardPrice = Number(card.dataset.price);
        const visible = Number.isNaN(limit) || cardPrice <= limit;
        card.style.display = visible ? "" : "none";
    }
}

function checkAuthentication() {
    const token = getCookie("access_token");
    const loginLink = document.getElementById("login-link");
    if (loginLink) {
        loginLink.style.display = token ? "none" : "inline-block";
    }
    return token;
}

document.addEventListener("DOMContentLoaded", async () => {
    const token = checkAuthentication();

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

    const placesList = document.getElementById("places-list");
    if (placesList) {
        const priceFilter = document.getElementById("price-filter");
        if (priceFilter) {
            priceFilter.addEventListener("change", (event) => {
                applyPriceFilter(event.target.value);
            });
        }

        try {
            const places = await fetchPlaces(token);
            displayPlaces(places);
            if (priceFilter) {
                applyPriceFilter(priceFilter.value);
            }
        } catch (err) {
            placesList.innerHTML = `<p role="alert">${escapeHTML(err.message)}</p>`;
        }
    }
});
