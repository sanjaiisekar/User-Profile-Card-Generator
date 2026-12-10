# User Profile Card Generator

A small Flask app: fill in a name, a short bio and an avatar image URL, and the page builds a profile card. The server checks every field, and the page shows user text exactly as typed (no HTML is run).

## How to run

```bash
pip install flask
python app.py                # serves http://127.0.0.1:5000
python check_profile.py      # in a second terminal: sends every test case
```

## API: `POST /profile`

Send JSON with `name`, `bio` and `image_url`.

| Field       | Rule                                                        |
|-------------|-------------------------------------------------------------|
| `name`      | Required text, 1–60 characters after trimming spaces        |
| `bio`       | Optional text, up to 280 characters after trimming          |
| `image_url` | Required, must start with `https://` and have a real host, no spaces, up to 2048 characters |

- **201** → `{"profile": {"name", "bio", "image_url"}}` (values trimmed)
- **400** → `{"errors": {"<field>": "<message>"}}` with one message per bad field (`body` if the request isn't a JSON object)

## Showing user text safely

The card is built in `static/app.js` with `document.createElement` and `textContent`, never `innerHTML`. Typing `<b>hi</b>` in the bio shows the tags as typed, not bold text. The avatar URL goes into `img.src` only after the server has accepted it as `https://`, so `javascript:` and `data:` URLs are refused.

## Features

- A live character counter for name and bio that turns red when over the limit
- The server's error messages appear under each field, and the first bad field gets focus
- Layout: two columns on desktop, one column on phones

## Screenshots

**Valid profile** (bio is `<b>hi</b>`, shown as text):

![Valid profile](screenshots/valid.png)

**Invalid profile** (empty name, bio over 280, `http://` URL):

![Invalid profile](screenshots/invalid.png)

## Test results

`python check_profile.py` → **20/20 passed** (6 valid cases, 14 invalid ones).

## Files

```
app.py                 Flask app: validate() and POST /profile
templates/index.html   The form page
static/app.js          Form handling, counters, errors, safe card building
static/style.css       Form and card styles
test_inputs.json       Test cases with the expected status codes
check_profile.py       Sends every test case to the server
screenshots/           valid.png, invalid.png
```
