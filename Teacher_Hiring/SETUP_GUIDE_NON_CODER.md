# Hugs and Giggles® — Teacher CV AI Auto-Extractor Setup Guide (5-Min Zero-Code)

Follow these simple steps once under **`hugsandgigglesahmd@gmail.com`** to connect your **Teacher CV Uploader & Hiring Hub** (`Teacher_CV_Uploader.html`) to **Google Drive + Google Sheets + Free Gemini AI**:

---

## Step 1: Create Your Free Gemini API Key (2 Minutes)
1. Sign in to Chrome with **`hugsandgigglesahmd@gmail.com`**.
2. Go to **Google AI Studio:** https://aistudio.google.com/apikey
3. Click **Create API Key** → choose a new project (or default project) → click **Copy** to copy your key (it starts with `AIza...`).
4. Keep this key ready for Step 3.

---

## Step 2: Create the Master Google Sheet (1 Minute)
1. Open Google Sheets: https://sheets.google.com (signed in as `hugsandgigglesahmd@gmail.com`).
2. Click **Blank spreadsheet** and name it: **`H&G Teacher Hiring 2027-28`**.
3. In the top menu, click **Extensions → Apps Script**.

---

## Step 3: Paste the Script & Add Your Gemini Key (2 Minutes)
1. In the Apps Script tab that opens, delete the empty `function myFunction() {}` text.
2. Open [`Teacher_CV_Google_Apps_Script.gs`](file:///c:/Users/Dell/Desktop/Hugs%20and%20Giggles%20Pre%20School/Teacher_Hiring/Teacher_CV_Google_Apps_Script.gs) in Notepad, copy all the code (`Ctrl + A`, `Ctrl + C`), and paste it into Apps Script (`Ctrl + V`). Click the **Save** icon (`Ctrl + S`).
3. On the left sidebar of Apps Script, click **Project Settings** (the gear icon ⚙️).
4. Scroll down to **Script Properties** → click **Add script property**:
   - **Property:** `GEMINI_API_KEY`
   - **Value:** *(paste your `AIza...` key from Step 1)*
   - Click **Save script properties**.
5. Go back to the **Editor** (`< >` icon on the left). In the top toolbar dropdown (next to Debug), select **`setupSheets`** and click **Run**.
   - Google will ask permission to access Sheets & Drive → click **Review permissions** → choose `hugsandgigglesahmd@gmail.com` → click **Advanced** → **Go to ... (unsafe)** → **Allow**.
   - Check your Google Sheet: you'll now see **`Teacher_CVs`** and **`Summary_Dashboard`** tabs created automatically!

---

## Step 4: Deploy as Web App (1 Minute)
1. In the top-right of Apps Script, click **Deploy → New deployment**.
2. Click the gear icon next to "Select type" → choose **Web app**.
3. Set:
   - **Description:** `H&G Teacher CV AI Extractor v1`
   - **Execute as:** `Me (hugsandgigglesahmd@gmail.com)`
   - **Who has access:** `Anyone`
4. Click **Deploy** → copy the **Web app URL** (`https://script.google.com/macros/s/...../exec`).

---

## Step 5: Connect to Your H&G Teacher CV Uploader!
1. Open [`Teacher_CV_Uploader.html`](file:///c:/Users/Dell/Desktop/Hugs%20and%20Giggles%20Pre%20School/Teacher_Hiring/Teacher_CV_Uploader.html) in Chrome or Edge.
2. Paste your **Web app URL** into the **Connect Google Sheet** box at the top and click **Save & Sync**.
3. Drag & drop any **PDF or Photo (`JPG/PNG`)** resume — the AI reads it automatically, saves the file to Google Drive (`H&G_Teacher_Resumes` folder), and adds a fully bifurcated candidate row to your Google Sheet & visual dashboard!

> **Need to update the code later?** In Apps Script, click **Deploy → Manage deployments → Edit (pencil icon) → Version: New version → Deploy** so the same URL stays active.
