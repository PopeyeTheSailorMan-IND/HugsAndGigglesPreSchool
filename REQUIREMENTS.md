# Hugs and Giggles® — System Requirements & New PC Setup

## Do You Need to Install Coding Tools?
**No!** Every design file, printable PDF, HTML form, `Poster_Maker.html`, `Project_Dashboard.html`, and `Teacher_CV_Uploader.html` works directly in **Google Chrome** or **Microsoft Edge** (already on Windows). You do **not** need Python, Node.js, or any coding libraries.

---

## What Is Needed on a New Windows Laptop

| Tool | Required? | Why It Is Needed |
| :--- | :--- | :--- |
| **Git for Windows** (`Git.Git`) | **Required** (for GitHub Sync) | Powers `Upload_to_GitHub.bat` so you can Pull & Push updates with 1 click. |
| **Google Chrome / Microsoft Edge** | Built into Windows | Opens `Poster_Maker.html`, `Project_Dashboard.html`, `Forms/*.html`, and `Teacher_CV_Uploader.html`. |
| **GitHub Desktop** *(Optional)* | Optional | Visual app for Pull/Push if you prefer buttons instead of `Upload_to_GitHub.bat`. |

---

## 1-Click New PC Setup Instructions

1. **Accept Collaborator Invite** on GitHub (sent by the project owner) and download/clone the repository:
   - Repository: `https://github.com/PopeyeTheSailorMan-IND/HugsAndGigglesPreSchool`
2. Open the project folder and double-click **`Setup_New_PC.bat`**.
   - It automatically checks and installs **Git for Windows** (using Windows `winget`).
   - It asks for your **Name** and **GitHub Email** once (if not already set).
   - It creates the **`Upload to GitHub`** shortcut with the orange cloud icon inside your folder.
3. Done! From now on, just double-click **`Upload to GitHub`** whenever you want to **Pull** your teammate's updates and **Push** your own changes.

---

## Optional: Teacher CV AI Auto-Extractor Setup
If you also want to upload Teacher CVs to Google Drive & Google Sheets from `Teacher_Hiring/Teacher_CV_Uploader.html`, no software installation is needed — just follow the 5-minute browser guide in:
- `Teacher_Hiring/SETUP_GUIDE_NON_CODER.md`
