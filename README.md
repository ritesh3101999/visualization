# Visualization Hub

Interactive, offline-first HTML visualizations for understanding algorithms, data structures, and computer science concepts.

**Live Hub (GitHub Pages):** https://ritesh3101999.github.io/visualization/

## Project Structure

```text
visualization/
├── index.html                                # Searchable hub page (GitHub Pages entry)
├── README.md                                 # Project guide
├── .gitignore
├── assets/
│   └── visualizations.js                     # Auto-generated registry loaded by index.html
├── scripts/
│   └── sync.py                               # Scans visualizations/ & root *.html -> assets/visualizations.js
└── visualizations/
    └── arrays-and-hashing/
        └── valid_anagram_visualizer.html     # Self-contained interactive visualizer
```

## View Locally

- **Direct open:** Open `index.html` in any browser (works offline via `file://`).
- **Local HTTP server (optional):**
  ```bash
  python3 -m http.server 8000
  ```
  Then open `http://localhost:8000`.

## Add a New Visualization

1. Place your self-contained `.html` file inside `visualizations/<topic>/` (e.g., `visualizations/trees/bfs_visualizer.html`) or in the project root.
   - Folder names like `arrays-and-hashing` automatically map to the category `Arrays & Hashing`.
   - Optional `<head>` tags override or enrich the card metadata:
     ```html
     <meta name="description" content="Short summary of what this visualizes" />
     <meta name="category" content="Arrays & Hashing" />
     <meta name="tags" content="dsa, strings, frequency-array" />
     ```
2. Run the sync script to update `assets/visualizations.js`:
   ```bash
   python3 scripts/sync.py
   ```
   *(Existing custom edits in `assets/visualizations.js` are preserved when re-running `scripts/sync.py`.)*
3. Commit and push to update GitHub Pages:
   ```bash
   git add .
   git commit -m "Add new visualization"
   git push
   ```
