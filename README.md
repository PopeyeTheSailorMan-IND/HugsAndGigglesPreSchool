# Hugs and Giggles® — Pre-Primary School & Day Care Workspace

Official design, printable stationery, brand guide, and project planning repository for **Hugs and Giggles® (H&G) Pre-Primary School & Day Care Facility**, Kasindra, Ahmedabad.

**Official Live Website:** https://hugsandgigglespreschool.netlify.app/ *(published exclusively from `public_site/` via `netlify.toml`)*

## What's Inside
- `public_site/` & `netlify.toml` — Live public school website (auto-deployed to Netlify on push to `main`; keeps internal files private)
- `BRAND_GUIDE.md` — Official school details, colors, sizes, and asset links
- `PROJECT_TRACKER.md` & `Project_Dashboard.html` — Master tracker and visual dashboard
- `Poster_Maker.html` — DIY browser-based poster maker
- `Hugs_and_Giggles_Scope_of_Work.pdf` — 3-Phase launch roadmap
- `Designing/` — Logos, social media creatives, and Launch Poster Pack PNGs/PDFs
- `Forms/` — Print-ready PDFs & HTML sources (Inquiry Form, Admission Form, Fees Receipt)
- `.agents/rules/` — Workspace brand rules

## How Both Team Members Collaborate (Pull & Push)

> **Recommended Easy App (No Coding Needed):** Install **GitHub Desktop** (free at https://desktop.github.com) on both computers.

### First-Time Setup for Your Friend (New PC)
1. Open the GitHub repository link in a browser and accept the **Collaborator Invite** (sent via GitHub Settings → Collaborators).
2. Download/clone the repository (via **GitHub Desktop** → **File → Clone Repository**, or `git clone`).
3. Double-click **`Setup_New_PC.bat`** inside the folder — it automatically installs **Git** (the only requirement, see `REQUIREMENTS.md`), sets your Git name/email, and creates the **`Upload to GitHub`** shortcut icon.

### Daily Workflow (Every Time Either of You Works)
1. **Before starting:** Click **Fetch origin / Pull origin** in GitHub Desktop (or run `git pull`) to get the latest updates.
2. **Make your edits** (add posters, update forms, edit files).
3. **Save & upload your work:**
   - Write a short summary (e.g., `"Updated admissions poster"`) and click **Commit to main**.
   - Click **Push origin** (or run `git push`) so the other person can pull it.

> **Tip:** Avoid editing the exact same file at the exact same time to prevent merge conflicts. Always **Pull** before you start and **Push** when you finish!
