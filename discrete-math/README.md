# Discrete Mathematics Study Desk

A personal study site built from the supplied *Discrete Mathematics* PDF. It follows the six chapters and section order in the book.

## Contents

- 6 chapters, 76 topics, 76 linked lessons, and 228 practice questions.
- Every lesson has a book-based summary, three questions, answers, and solution steps.
- Sources are stored in `content/chapter*.json`; `build_data.py` exports SQLite and `static/data.json`.
- `verify_links.py` checks each distinct YouTube video through YouTube oEmbed and refreshes its title.

## Run locally on Windows

1. Install Python 3.10 or newer.
2. Open PowerShell in this folder and run:
   ```powershell
   python app.py
   ```
3. Open `http://127.0.0.1:8000`.
4. Keep PowerShell open while studying. Press `Ctrl+C` to stop the server.

The local server binds only to `127.0.0.1`. Local completion state is saved to SQLite and browser storage. On GitHub Pages, completion state is saved in that browser.

## GitHub Pages

The existing repository workflow publishes `static/`. This project’s site is published under `static/discrete-math/` at:

`https://mohamedmahmoud0884-glitch.github.io/m/discrete-math/`

YouTube videos are embedded; they are not downloaded.
