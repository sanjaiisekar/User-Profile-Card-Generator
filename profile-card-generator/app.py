"""User Profile Card Generator - Flask backend.

POST /profile validates a profile and returns it, or returns field errors.
Limits (from api_contract.md): name <= 60 chars, bio <= 280 chars,
image_url must be an https:// URL.
"""
from urllib.parse import urlparse

from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

NAME_MAX = 60
BIO_MAX = 280
URL_MAX = 2048


def validate(data):
    """Return (clean_profile, errors). errors is a dict of field -> message."""
    errors = {}

    if not isinstance(data, dict):
        return None, {"body": "Send a JSON object with name, bio and image_url."}

    name = data.get("name")
    bio = data.get("bio", "")
    image_url = data.get("image_url")

    # name: required string, 1-60 characters after trimming
    if not isinstance(name, str) or not name.strip():
        errors["name"] = "Name is required."
    elif len(name.strip()) > NAME_MAX:
        errors["name"] = f"Name must be {NAME_MAX} characters or fewer."

    # bio: optional string, at most 280 characters
    if bio is None:
        bio = ""
    if not isinstance(bio, str):
        errors["bio"] = "Bio must be text."
    elif len(bio.strip()) > BIO_MAX:
        errors["bio"] = f"Bio must be {BIO_MAX} characters or fewer."

    # image_url: required, https:// only, with a real host
    if not isinstance(image_url, str) or not image_url.strip():
        errors["image_url"] = "Image URL is required."
    else:
        url = image_url.strip()
        parsed = urlparse(url)
        if len(url) > URL_MAX:
            errors["image_url"] = "Image URL is too long."
        elif parsed.scheme != "https" or not url.lower().startswith("https://"):
            errors["image_url"] = "Image URL must start with https://"
        elif not parsed.netloc or any(c.isspace() for c in url):
            errors["image_url"] = "Image URL is not a valid web address."

    if errors:
        return None, errors

    return {
        "name": name.strip(),
        "bio": bio.strip(),
        "image_url": image_url.strip(),
    }, {}


@app.get("/")
def index():
    return render_template("index.html", name_max=NAME_MAX, bio_max=BIO_MAX)


@app.post("/profile")
def create_profile():
    data = request.get_json(silent=True)
    if data is None:
        return jsonify({"errors": {"body": "Request body must be valid JSON."}}), 400

    profile, errors = validate(data)
    if errors:
        return jsonify({"errors": errors}), 400

    return jsonify({"profile": profile}), 201


if __name__ == "__main__":
    app.run(debug=True, port=5000)
