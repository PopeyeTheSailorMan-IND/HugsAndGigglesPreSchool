# Hugs and Giggles® — 24/7 AI Receptionist & Digital Admission Form Setup Guide (5 Minutes)

Follow these simple steps under **`hugsandgigglesahmd@gmail.com`** to connect your Digital Admission Form + 24/7 AI Receptionist (`H&G_Admission_Assistant.html`) to Google Sheets!

---

## Step 1: Create the Master Google Sheet (1 Minute)
1. Sign in to Google Sheets (https://sheets.google.com) using **`hugsandgigglesahmd@gmail.com`**.
2. Create a new blank spreadsheet named: **`H&G Admissions 2027-28`**.
3. Click **Extensions → Apps Script**.

---

## Step 2: Paste the Script & Optional Free Gemini AI Key (2 Minutes)
1. Delete the default empty function and paste all code from [`Admissions_Google_Apps_Script.gs`](file:///c:/Users/Dell/Desktop/Hugs%20and%20Giggles%20Pre%20School/Admissions/Admissions_Google_Apps_Script.gs). Click **Save** (`Ctrl + S`).
2. *(Optional — enables open-ended AI chat answers in English & ગુજરાતી; even without it, the form has a built-in instant FAQ engine!)*
   - In Apps Script left sidebar → **Project Settings (gear ⚙️) → Script Properties → Add script property**:
     - **Property:** `GEMINI_API_KEY`
     - **Value:** *(paste your free key from https://aistudio.google.com/apikey — you can reuse the exact same key from Teacher Hiring!)*
3. Go back to **Editor (`< >`)**, select **`setupSheets`** in the top toolbar dropdown, and click **Run** (approve permissions once).
   - Check your Google Sheet: you will now see **`Admissions_Data`**, **`Summary_Dashboard`**, and **`Launch_Checklist`** tabs created automatically!

---

## Step 3: Deploy as Web App (1 Minute)
1. Click **Deploy → New deployment → Type: Web app**.
2. Set **Execute as:** `Me (hugsandgigglesahmd@gmail.com)` and **Who has access:** `Anyone`.
3. Click **Deploy** and copy the **Web app URL** (`https://script.google.com/macros/s/.../exec`).

---

## Step 4: Connect URL & Host Online for Parents (2 Minutes)
1. Open [`H&G_Admission_Assistant.html`](file:///c:/Users/Dell/Desktop/Hugs%20and%20Giggles%20Pre%20School/Admissions/H&G_Admission_Assistant.html) in Chrome/Edge, OR add `?setup=1` at the end of the URL (or click the tiny **Owner Setup & QR** link in the footer).
2. Paste your Web App URL and click **Save & Test**.
   - **Pro Tip for Sharing With Parents Everywhere:** Tell Antigravity `"Lock my Admission Apps Script URL into H&G_Admission_Assistant.html"` once you copy your URL — I will bake it directly into the HTML file so every parent opening your hosted link automatically connects to your Google Sheet with zero setup!
3. To give parents a public `https://...` link (for WhatsApp Auto-Greeting, Instagram Bio, Meta Ads & QR Codes):
   - Push this repo using your existing `Upload_to_GitHub.bat` and turn on **GitHub Pages** in repository Settings (free!), **OR** drag the `Admissions/` folder onto https://app.netlify.com/drop (takes 20 seconds, free!).
4. Paste your live public URL into:
   - Your **WhatsApp Business Greeting & Quick Replies** ([WhatsApp_Business_Templates.md](file:///c:/Users/Dell/Desktop/Hugs%20and%20Giggles%20Pre%20School/Admissions/WhatsApp_Business_Templates.md))
   - The **Printable QR Code Generator** inside `H&G_Admission_Assistant.html?setup=1` (to download your QR PNG for flyers & standees!).
