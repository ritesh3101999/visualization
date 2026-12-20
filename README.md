# Visualization Hub

A lightweight, offline-first collection of interactive HTML visualizations for learning and understanding algorithms, data structures, and technical concepts.

## View Visualizations

### Locally
- **Direct open:** Open `index.html` directly in any browser.
- **Local HTTP server (optional):**
  ```bash
  python3 -m http.server 8000
  ```
  Then open `http://localhost:8000`.

### On GitHub Pages
Once pushed to GitHub:
1. Go to **Repository Settings → Pages**.
2. Under **Build and deployment**, choose **Deploy from a branch**.
3. Select branch `main` and folder `/ (root)`, then click **Save**.
4. Your hub will be live at `https://<your-username>.github.io/<repo-name>/`.

## Add a New Visualization

1. Add any self-contained `.html` visualization file to the root directory or inside `visualizations/`.
   - Optional HTML metadata tags inside `<head>` are automatically detected:
     ```html
     <meta name="description" content="Short summary of what this visualizes" />
     <meta name="category" content="Arrays & Hashing" />
     <meta name="tags" content="dsa, strings, frequency-array" />
     ```
2. Run the sync script to update `visualizations.js` (which powers `index.html`):
   ```bash
   python3 sync.py
   ```
   *(Existing custom edits in `visualizations.js` are preserved when re-running `sync.py`.)*
3. Commit and push:
   ```bash
   git add .
   git commit -m "Add new visualization"
   git push
   ```
