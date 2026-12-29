# Math Study Desk

A personal math study website based on the supplied *Mathematics* PDF. It contains the book's six chapters and all 46 numbered sections, in their original order. Videos from your study notes are placed under the matching book topics.

## Included content

- 6 chapters and 46 book sections.
- 55 YouTube videos, each with a summary and three practice questions with hidden answers and solution steps.
- SQLite database at `data\study.sqlite3` and static JSON at `static\data.json`.

YouTube videos are embedded and never downloaded. Progress is stored in SQLite on localhost and in browser storage on GitHub Pages.

## GitHub Pages

The workflow in `.github/workflows/pages.yml` publishes the contents of `static/` when `main` is updated. Progress is saved separately in each browser.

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

## Discrete Mathematics

A separate study desk is available at [Discrete Mathematics](https://mohamedmahmoud0884-glitch.github.io/m/discrete-math/). Its source and local Windows instructions are in [discrete-math/README.md](discrete-math/README.md).
