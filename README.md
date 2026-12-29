# Math Study Desk

A personal math study website based on all six chapters in the supplied *Mathematics* PDF. It follows the book’s chapter and section order, stores topics, videos, summaries and review questions in SQLite, and exports the content to static JSON for the HTML/CSS/JS frontend. YouTube videos are embedded; no videos are downloaded.

## Included chapters

1. Functions and Limits — 7 sections
2. Differentiation — 7 sections
3. Transcendental Functions — 9 sections
4. Logarithmic Functions — 8 sections
5. Integration — 5 sections
6. Integration Techniques — 10 sections

Each video has a short summary and three review questions with expandable answers and solution steps. Summaries use the book where YouTube transcript text could not be retrieved. Progress is stored in SQLite when using the Python server and in browser storage on GitHub Pages. Search filters the current chapter.

## GitHub Pages

The workflow in `.github/workflows/pages.yml` publishes the contents of `static/` whenever `main` is updated. The Pages site is public, and progress is saved separately in each browser.

## Run on Windows

1. Install Python 3.10 or newer if needed.
2. Open PowerShell and run:
   ```powershell
   cd "$env:USERPROFILE\Documents\Codex\2026-12-24\new-chat\outputs\math-study"
   python app.py
   ```
3. Open `http://127.0.0.1:8000` in a browser.
4. Leave the PowerShell window open while studying. Press `Ctrl+C` there to stop the local server.

The server listens only on localhost. SQLite data is in `data\study.sqlite3`; the static data export is `static\data.json`.
