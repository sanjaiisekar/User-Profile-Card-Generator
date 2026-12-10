// Profile Card Generator - front end.
// All user text goes into the page with textContent, never innerHTML,
// so typing <b>hi</b> shows the tags as typed instead of bold text.

(function () {
  const LIMITS = window.LIMITS || { name: 60, bio: 280 };
  const FIELDS = ["name", "bio", "image_url"];

  const form = document.getElementById("profile-form");
  const submitBtn = document.getElementById("submit-btn");
  const cardSlot = document.getElementById("card-slot");

  const inputs = {
    name: document.getElementById("name"),
    bio: document.getElementById("bio"),
    image_url: document.getElementById("image_url"),
  };

  // ---- character counters ----
  function updateCounter(field) {
    const counter = document.getElementById(field + "-counter");
    if (!counter) return;
    const length = inputs[field].value.trim().length;
    counter.textContent = length + " / " + LIMITS[field];
    counter.classList.toggle("over", length > LIMITS[field]);
  }

  ["name", "bio"].forEach(function (field) {
    inputs[field].addEventListener("input", function () {
      updateCounter(field);
      clearError(field);
    });
    updateCounter(field);
  });
  inputs.image_url.addEventListener("input", function () { clearError("image_url"); });

  // ---- error display ----
  function setError(field, message) {
    const el = document.getElementById(field + "-error");
    if (el) el.textContent = message;
    const input = inputs[field];
    if (input) {
      input.closest(".field").classList.add("invalid");
      input.setAttribute("aria-invalid", "true");
    }
  }

  function clearError(field) {
    const el = document.getElementById(field + "-error");
    if (el) el.textContent = "";
    const input = inputs[field];
    if (input) {
      input.closest(".field").classList.remove("invalid");
      input.removeAttribute("aria-invalid");
    }
  }

  function clearAllErrors() {
    FIELDS.concat(["body"]).forEach(clearError);
  }

  // ---- card building (createElement + textContent only) ----
  function buildCard(profile) {
    const card = document.createElement("article");
    card.className = "profile-card";

    const banner = document.createElement("div");
    banner.className = "profile-card__banner";

    const body = document.createElement("div");
    body.className = "profile-card__body";

    const img = document.createElement("img");
    img.className = "profile-card__avatar";
    img.src = profile.image_url;            // server only accepts https:// URLs
    img.alt = "Avatar of " + profile.name;  // alt is an attribute, never parsed as HTML
    img.referrerPolicy = "no-referrer";

    const name = document.createElement("h3");
    name.className = "profile-card__name";
    name.textContent = profile.name;

    const bio = document.createElement("p");
    bio.className = "profile-card__bio";
    if (profile.bio) {
      bio.textContent = profile.bio;
    } else {
      bio.textContent = "No bio yet.";
      bio.classList.add("empty");
    }

    body.append(img, name, bio);
    card.append(banner, body);
    return card;
  }

  function showCard(profile) {
    cardSlot.replaceChildren(buildCard(profile));
  }

  // ---- submit ----
  form.addEventListener("submit", async function (event) {
    event.preventDefault();
    clearAllErrors();

    const payload = {
      name: inputs.name.value,
      bio: inputs.bio.value,
      image_url: inputs.image_url.value,
    };

    submitBtn.disabled = true;
    try {
      const response = await fetch("/profile", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await response.json().catch(function () { return {}; });

      if (response.status === 201 && data.profile) {
        showCard(data.profile);
      } else if (data.errors) {
        Object.keys(data.errors).forEach(function (field) {
          setError(field, data.errors[field]);
        });
        const first = FIELDS.find(function (f) { return data.errors[f]; });
        if (first) inputs[first].focus();
      } else {
        setError("body", "Something went wrong. Please try again.");
      }
    } catch (err) {
      setError("body", "Could not reach the server. Is it running?");
    } finally {
      submitBtn.disabled = false;
    }
  });
})();
