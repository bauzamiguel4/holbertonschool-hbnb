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

function getPlaceIdFromURL() {
    return getQueryParam("id");
}

function escapeHTML(value) {
    return String(value ?? "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
}

function isAddReviewPage() {
    return window.location.pathname.endsWith("/add_review.html") || window.location.pathname.endsWith("add_review.html");
}

function checkAuthentication(required = false) {
    const token = getCookie("access_token");
    const loginLink = document.getElementById("login-link");
    if (loginLink) {
        loginLink.style.display = token ? "none" : "inline-block";
    }
    const addReviewSection = document.getElementById("add-review");
    if (addReviewSection) {
        addReviewSection.style.display = token ? "block" : "none";
    }
    const addReviewLink = document.getElementById("add-review-link");
    const placeId = getPlaceIdFromURL();
    if (addReviewLink && placeId) {
        addReviewLink.href = `add_review.html?id=${encodeURIComponent(placeId)}`;
    }
    if (required && !token) {
        window.location.href = "index.html";
        return null;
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

async function fetchPlaceDetails(token, placeId) {
    const headers = {};
    if (token) {
        headers.Authorization = `Bearer ${token}`;
    }

    const response = await fetch(`${API_BASE_URL}/places/${encodeURIComponent(placeId)}`, {
        method: "GET",
        headers,
    });

    if (!response.ok) {
        throw new Error(`Failed to fetch place details (${response.status})`);
    }

    return response.json();
}

async function fetchPlaceReviews(token, placeId) {
    const headers = {};
    if (token) {
        headers.Authorization = `Bearer ${token}`;
    }

    const response = await fetch(`${API_BASE_URL}/places/${encodeURIComponent(placeId)}/reviews`, {
        method: "GET",
        headers,
    });

    if (!response.ok) {
        return [];
    }

    const data = await response.json();
    return Array.isArray(data) ? data : (data.reviews || []);
}

function displayReviews(reviews) {
    const reviewsList = document.getElementById("reviews-list");
    if (!reviewsList) {
        return;
    }

    reviewsList.innerHTML = "";
    if (!reviews.length) {
        reviewsList.innerHTML = "<p>No reviews yet.</p>";
        return;
    }

    for (const review of reviews) {
        const card = document.createElement("article");
        card.className = "review-card";

        const author = review.user
            ? `${review.user.first_name || ""} ${review.user.last_name || ""}`.trim()
            : (review.user_name || review.user_id || "Anonymous");
        const rating = escapeHTML(review.rating ?? "");
        const comment = escapeHTML(review.text || review.comment || "");

        card.innerHTML = `
            <p><strong>${escapeHTML(author)}</strong> — Rating: ${rating}/5</p>
            <p>${comment}</p>
        `;

        reviewsList.appendChild(card);
    }
}

function displayPlaceDetails(place) {
    const detailsSection = document.getElementById("place-details");
    if (!detailsSection) {
        return;
    }

    const title = escapeHTML(place.title || place.name || "Place Details");
    const description = escapeHTML(place.description || "No description provided.");
    const price = Number(place.price ?? place.price_by_night ?? 0).toFixed(2);
    const hostName = place.owner
        ? `${place.owner.first_name || ""} ${place.owner.last_name || ""}`.trim()
        : (place.owner_id || "Unknown");
    const coords = place.latitude !== undefined && place.longitude !== undefined
        ? `${escapeHTML(place.latitude)}, ${escapeHTML(place.longitude)}`
        : "N/A";

    const amenities = Array.isArray(place.amenities) ? place.amenities : [];
    const amenityItems = amenities.length
        ? amenities.map((item) => `<li>${escapeHTML(typeof item === "string" ? item : (item.name || item.id))}</li>`).join("")
        : "<li>None listed</li>";

    detailsSection.innerHTML = `
        <h1 id="place-title">${title}</h1>
        <div id="place-info" class="place-info">
            <p><strong>Host:</strong> ${escapeHTML(hostName)}</p>
            <p><strong>Price per night:</strong> $${escapeHTML(price)}</p>
            <p><strong>Coordinates:</strong> ${coords}</p>
            <p><strong>Description:</strong> ${description}</p>
            <div>
                <strong>Amenities:</strong>
                <ul>${amenityItems}</ul>
            </div>
        </div>
    `;

    if (Array.isArray(place.reviews)) {
        displayReviews(place.reviews);
    }
}

async function submitReview(token, placeId, text, rating) {
    const response = await fetch(`${API_BASE_URL}/reviews/`, {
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

    const payload = await response.json().catch(() => ({}));
    if (!response.ok) {
        const message = payload.message || payload.error || response.statusText || "Failed to submit review";
        throw new Error(message);
    }

    return payload;
}

document.addEventListener("DOMContentLoaded", async () => {
    const requiredAuth = isAddReviewPage();
    const token = checkAuthentication(requiredAuth);
    if (requiredAuth && !token) {
        return;
    }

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

    const placeDetails = document.getElementById("place-details");
    if (placeDetails) {
        const placeId = getPlaceIdFromURL();
        if (!placeId) {
            placeDetails.innerHTML = '<p role="alert">Missing place ID in URL.</p>';
            return;
        }

        try {
            const place = await fetchPlaceDetails(token, placeId);
            displayPlaceDetails(place);
            if (!Array.isArray(place.reviews)) {
                const reviews = await fetchPlaceReviews(token, placeId);
                displayReviews(reviews);
            }
        } catch (err) {
            placeDetails.innerHTML = `<p role="alert">${escapeHTML(err.message)}</p>`;
        }

        const inlineReviewForm = document.getElementById("review-form");
        if (inlineReviewForm) {
            const statusEl = document.getElementById("review-status");
            inlineReviewForm.addEventListener("submit", async (event) => {
                event.preventDefault();
                const currentToken = getCookie("access_token");
                if (!currentToken) {
                    window.location.href = "index.html";
                    return;
                }

                const rating = document.getElementById("rating").value;
                const text = document.getElementById("review-text").value.trim();

                try {
                    await submitReview(currentToken, placeId, text, rating);
                    if (statusEl) {
                        statusEl.textContent = "Review submitted successfully.";
                    }
                    inlineReviewForm.reset();
                    const updatedPlace = await fetchPlaceDetails(currentToken, placeId);
                    displayPlaceDetails(updatedPlace);
                    if (!Array.isArray(updatedPlace.reviews)) {
                        const reviews = await fetchPlaceReviews(currentToken, placeId);
                        displayReviews(reviews);
                    }
                } catch (err) {
                    if (statusEl) {
                        statusEl.textContent = `Failed to submit review: ${err.message}`;
                    }
                }
            });
        }
        return;
    }

    const standaloneReviewForm = document.getElementById("review-form");
    if (standaloneReviewForm) {
        const placeId = getPlaceIdFromURL();
        const statusEl = document.getElementById("review-status");
        const submitBtn = standaloneReviewForm.querySelector('button[type="submit"]');

        if (!placeId) {
            if (statusEl) {
                statusEl.textContent = "Missing place ID in URL.";
            }
            if (submitBtn) {
                submitBtn.disabled = true;
            }
            return;
        }

        standaloneReviewForm.addEventListener("submit", async (event) => {
            event.preventDefault();
            const currentToken = checkAuthentication(true);
            if (!currentToken) {
                return;
            }

            const rating = document.getElementById("rating").value;
            const text = document.getElementById("review-text").value.trim();

            if (submitBtn) {
                submitBtn.disabled = true;
            }

            try {
                await submitReview(currentToken, placeId, text, rating);
                standaloneReviewForm.reset();
                if (statusEl) {
                    statusEl.textContent = "Review submitted successfully.";
                }
            } catch (err) {
                if (statusEl) {
                    statusEl.textContent = `Failed to submit review: ${err.message}`;
                }
            } finally {
                if (submitBtn) {
                    submitBtn.disabled = false;
                }
            }
        });
    }
});
