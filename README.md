# Cyber Escape Room

A browser-based escape room built with Flask. You are locked inside a hostile system and must break out by solving cybersecurity puzzles: decrypting classic ciphers, writing firewall logic in your head, and digging hidden messages out of text and images. Progress, score and hints are tracked per session, with a time bonus for fast escapes.

![Welcome page](docs/screenshots/welcome.png)

## Features

Three game modes, each a sequence of locks that must be solved in order:

- **Cipher Locks** (5 levels): Caesar, Playfair, Hill, Vigenere, and Base64 + ROT13.
- **Security Grid** (5 levels): read an ordered list of firewall rules (first matching rule wins) and pick the one connection that is allowed through.
- **Hidden Clues** (3 levels): acrostic (first letters of each line), punctuation code, and image LSB steganography.

Every puzzle has a hint button. The image level ships with a real LSB decoder (`stegon.level_3_image_lsb`).

| Puzzle menu | Cipher Locks |
| --- | --- |
| ![Puzzle menu](docs/screenshots/puzzle-menu.png) | ![Cipher Locks](docs/screenshots/cipher-locks.png) |

| Security Grid | Hidden Clues |
| --- | --- |
| ![Security Grid](docs/screenshots/security-grid.png) | ![Hidden Clues](docs/screenshots/hidden-clues.png) |

## Scoring

- Base score per level: 50, 75, 100, 125, 150 (level 1 to 5).
- Each hint costs 50 points (the score never drops below 0).
- Finishing a mode in 10 minutes or less: +200 points.
- Finishing a mode in more than 20 minutes: -100 points.

## Tech stack

- Python 3, Flask (routing, templates, cookie sessions)
- Pillow (image LSB decoding), NumPy (Hill cipher matrix maths)
- Plain HTML/CSS (Jinja2 templates), no JavaScript framework
- pytest for tests

## Run locally

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000. Configuration is read from environment variables:

| Variable | Default | Purpose |
| --- | --- | --- |
| `HOST` | `127.0.0.1` | Interface to bind to |
| `PORT` | `5000` | Port |
| `FLASK_DEBUG` | off | Set to `1` to enable debug mode (never expose this to a network) |
| `SECRET_KEY` | random per start | Flask session signing key; set it to keep sessions across restarts |

## Run with Docker

```bash
docker run --rm -p 127.0.0.1:5000:5000 -e HOST=0.0.0.0 -v "$PWD:/app" -w /app python:3.12-slim sh -c "pip install -q -r requirements.txt && python app.py"
```

## Run the tests

```bash
pip install -r requirements.txt
python -m pytest
```

Or in Docker:

```bash
docker run --rm -v "$PWD:/app" -w /app python:3.12-slim sh -c "pip install -q -r requirements.txt && python -m pytest -q"
```

The tests cover correct and incorrect answers for one level of each mode, the hint penalty, progress tracking, session state round-tripping, and the image LSB decoder.

## Project structure

```
cyber-escape-room/
|-- app.py              Flask routes, session handling, scoring at the end screen
|-- game_engine.py      Game state, answer checking, hints, scoring
|-- encryption.py       Cipher Locks puzzle data and decryption helpers
|-- network.py          Security Grid puzzle data and rule matching
|-- stegon.py           Hidden Clues descriptions and the image LSB decoder
|-- templates/          Jinja2 pages (welcome, menu, one per mode, end screen)
|-- static/
|   |-- css/styles.css
|   `-- images/         Background art and the steganography image
|-- tests/              pytest suite
|-- docs/screenshots/   Images used in this README
|-- requirements.txt
`-- LICENSE
```

## Spoiler note

The answers live in the source (`encryption.py`, `network.py`, `game_engine.py`). If you want to play it properly, do not read those files first.

## Limitations

- Game state is stored in the Flask session cookie, so there are no accounts, leaderboards or persistence across browsers.
- Puzzles are fixed; there is no randomisation or level editor.
- The time bonus is measured from when a mode is started, using server time.
- Designed as a learning project; it has not been hardened for public hosting. Use a real WSGI server and set `SECRET_KEY` if you deploy it.

## Credits

Team project at AASTMT (Computer Science - Cybersecurity). Project lead: Saif Ossama.

Released under the MIT License.
