const API_BASE_URL = window.location.hostname.endsWith(".app.github.dev")
    ? `https://${window.location.hostname.replace("-5500.", "-5000.")}/api/v1`
    : "http://127.0.0.1:5000/api/v1";

function getCookie(name) {
    const row = document.cookie
        .split("; ")
        .find((item) => item.startsWith(`${name}=`));
    return row ? decodeURIComponent(row.split("=").slice(1).join("=")) : null;
}

function setCookie(name, value, days = 1) {
    document.cookie = `${name}=${encodeURIComponent(value)}; path=/; max-age=${days * 86400}; SameSite=Lax`;
}

function getPlaceId() {
    return new URLSearchParams(window.location.search).get("id");
}

function escapeHTML(str) {
    return String(str ?? "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
}

function syncNavAndAuth() {
    const token = getCookie("access_token");
    const loginLink = document.getElementById("login-link");
    if (loginLink) {
        loginLink.style.display = token ? "none" : "inline-block";
    }
    const addReviewSection = document.getElementById("add-review");
    if (addReviewSection) {
        addReviewSection.style.display = token ? "block" : "none";
    }
    const reviewLink = document.getElementById("add-review-link");
    const placeId = getPlaceId();
    if (reviewLink && placeId) {
        reviewLink.href = `add_review.html?id=${encodeURIComponent(placeId)}`;
    }
    return token;
}

async function login(email, password) {
    const res = await fetch(`${API_BASE_URL}/auth/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password }),
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
        throw new Error(data.error || data.message || res.statusText);
    }
    setCookie("access_token", data.access_token, 1);
}

async function fetchPlaces(token) {
    const headers = token ? { Authorization: `Bearer ${token}` } : {};
    const res = await fetch(`${API_BASE_URL}/places/`, { headers });
    if (!res.ok) {
        throw new Error(`Could not load places (${res.status})`);
    }
    return res.json();
}

function renderPlaces(places) {
    const container = document.getElementById("places-list");
    if (!container) return;
    container.innerHTML = "";
    if (!places.length) {
        container.innerHTML = "<p>No places available.</p>";
        return;
    }
    for (const place of places) {
        const price = Number(place.price ?? 0);
        const card = document.createElement("article");
        card.className = "place-card";
        card.dataset.price = String(price);
        card.innerHTML = `
            <h2>${escapeHTML(place.title)}</h2>
            <p class="price"><strong>$${price.toFixed(2)}</strong> / night</p>
            <p>${escapeHTML(place.description || "")}</p>
            <a class="details-button" href="place.html?id=${encodeURIComponent(place.id)}">View Details</a>
        `;
        container.appendChild(card);
    }
}

function filterByPrice(value) {
    const max = value === "all" ? Infinity : Number(value);
    document.querySelectorAll("#places-list .place-card").forEach((card) => {
        const price = Number(card.dataset.price);
        card.style.display = price <= max ? "" : "none";
    });
}

async function fetchPlaceDetails(token, placeId) {
    const headers = token ? { Authorization: `Bearer ${token}` } : {};
    const res = await fetch(`${API_BASE_URL}/places/${encodeURIComponent(placeId)}`, { headers });
    if (!res.ok) {
        throw new Error(`Place not found (${res.status})`);
    }
    return res.json();
}

function renderReviews(reviews) {
    const list = document.getElementById("reviews-list");
    if (!list) return;
    list.innerHTML = "";
    if (!reviews.length) {
        list.innerHTML = "<p>No reviews yet.</p>";
        return;
    }
    for (const r of reviews) {
        const card = document.createElement("article");
        card.className = "review-card";
        const author = r.user
            ? `${r.user.first_name || ""} ${r.user.last_name || ""}`.trim()
            : (r.user_id || "Guest");
        card.innerHTML = `
            <p><strong>${escapeHTML(author)}</strong> — ${escapeHTML(r.rating)}/5</p>
            <p>${escapeHTML(r.text)}</p>
        `;
        list.appendChild(card);
    }
}

function renderPlaceDetails(place) {
    const section = document.getElementById("place-details");
    if (!section) return;
    const host = place.owner
        ? `${place.owner.first_name || ""} ${place.owner.last_name || ""}`.trim()
        : place.owner_id;
    const amenities = (place.amenities || [])
        .map((a) => `<li>${escapeHTML(a.name || a.id)}</li>`)
        .join("");
    section.innerHTML = `
        <h1 id="place-title">${escapeHTML(place.title)}</h1>
        <div id="place-info" class="place-info">
            <p><strong>Host:</strong> ${escapeHTML(host)}</p>
            <p><strong>Price:</strong> $${Number(place.price ?? 0).toFixed(2)} / night</p>
            <p><strong>Description:</strong> ${escapeHTML(place.description || "")}</p>
            <div>
                <strong>Amenities:</strong>
                <ul>${amenities || "<li>None listed</li>"}</ul>
            </div>
        </div>
    `;
    renderReviews(place.reviews || []);
}

async function postReview(token, placeId, text, rating) {
    const res = await fetch(`${API_BASE_URL}/reviews/`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
            place_id: placeId,
            text,
            rating: Number(rating),
        }),
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
        throw new Error(data.error || data.message || res.statusText);
    }
    return data;
}

document.addEventListener("DOMContentLoaded", async () => {
    const onAddReviewPage = window.location.pathname.endsWith("add_review.html");
    const token = syncNavAndAuth();
    if (onAddReviewPage && !token) {
        window.location.href = "index.html";
        return;
    }
    const loginForm = document.getElementById("login-form");
    if (loginForm) {
        const errorEl = document.getElementById("login-error");
        loginForm.addEventListener("submit", async (e) => {
            e.preventDefault();
            errorEl.textContent = "";
            try {
                await login(
                    document.getElementById("email").value.trim(),
                    document.getElementById("password").value
                );
                window.location.href = "index.html";
            } catch (err) {
                errorEl.textContent = `Login failed: ${err.message}`;
            }
        });
    }
    const placesList = document.getElementById("places-list");
    if (placesList) {
        const filter = document.getElementById("price-filter");
        if (filter) {
            filter.addEventListener("change", (e) => filterByPrice(e.target.value));
        }
        try {
            const places = await fetchPlaces(token);
            renderPlaces(places);
        } catch (err) {
            placesList.innerHTML = `<p role="alert">${escapeHTML(err.message)}</p>`;
        }
    }
    const placeDetails = document.getElementById("place-details");
    if (placeDetails) {
        const placeId = getPlaceId();
        if (!placeId) {
            placeDetails.innerHTML = '<p role="alert">Missing place ID.</p>';
            return;
        }
        try {
            renderPlaceDetails(await fetchPlaceDetails(token, placeId));
        } catch (err) {
            placeDetails.innerHTML = `<p role="alert">${escapeHTML(err.message)}</p>`;
        }
    }
    const reviewForm = document.getElementById("review-form");
    if (reviewForm) {
        const placeId = getPlaceId();
        const statusEl = document.getElementById("review-status");
        reviewForm.addEventListener("submit", async (e) => {
            e.preventDefault();
            const currentToken = getCookie("access_token");
            if (!currentToken) {
                window.location.href = "index.html";
                return;
            }
            if (!placeId) {
                statusEl.textContent = "Missing place ID.";
                return;
            }
            try {
                await postReview(
                    currentToken,
                    placeId,
                    document.getElementById("review-text").value.trim(),
                    document.getElementById("rating").value
                );
                reviewForm.reset();
                statusEl.textContent = "Review submitted.";
                if (placeDetails) {
                    renderPlaceDetails(await fetchPlaceDetails(currentToken, placeId));
                }
            } catch (err) {
                statusEl.textContent = `Error: ${err.message}`;
            }
        });
    }
});
