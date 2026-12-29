# Math Study Desk

A personal math study website based on the supplied *Mathematics* PDF. The six numbered chapters and all 46 numbered sections appear in the same order as the book. A separate supplemental section holds two videos from the user's study notes, and a final section exposes the book's six problem sheets (printed pages 299–310).

## Included content

- Chapters 1–6: all 46 numbered sections, in book order.
- 55 verified YouTube links, each with a summary and three practice questions with hidden answers and solution steps.
- Supplemental topics from your notes: parametric differentiation and trigonometric integral identities.
- Book problem sheets 1–6. These are labeled as practice sheets without lesson videos; use the supplied PDF pages listed on each sheet.
- SQLite database at `data\study.sqlite3` and static JSON at `static\data.json`.

Summaries use book content when transcripts were unavailable. YouTube videos are embedded, never downloaded. Progress is stored in SQLite on localhost and in browser storage on GitHub Pages.

## GitHub Pages

The workflow in `.github/workflows/pages.yml` publishes the contents of `static/` when `main` is updated. The Pages site is public, and progress is saved separately in each browser.

## Run on Windows

1. Install Python 3.10 or newer.
2. Open PowerShell and run:
   ```powershell
   cd "$env:USERPROFILE\Documents\Codex\2026-12-24\new-chat\outputs\math-study"
   python app.py
   ```
3. Open `http://127.0.0.1:8000` in a browser.
4. Leave PowerShell open while studying. Press `Ctrl+C` there to stop the server.

The server listens only on localhost.
