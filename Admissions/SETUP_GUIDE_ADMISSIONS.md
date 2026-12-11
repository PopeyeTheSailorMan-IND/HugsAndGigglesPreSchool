# Hugs and Giggles® — Staff Inquiry Desk & Google Sheet Setup Guide (5 Minutes)

Follow these steps under **`hugsandgigglesahmd@gmail.com`** to connect your **Staff Inquiry & Follow-Up Desk** ([H&G_Staff_Inquiry_Desk.html](file:///c:/Users/Dell/Desktop/Hugs%20and%20Giggles%20Pre%20School/Admissions/H&G_Staff_Inquiry_Desk.html)) to Google Sheets and access it from **any PC or phone**!

---

## Step 1: Create the Master Google Sheet (1 Minute)
1. Sign in to Google Sheets (https://sheets.google.com) using **`hugsandgigglesahmd@gmail.com`**.
2. Create a new blank spreadsheet named: **`H&G Admissions 2027-28`**.
3. Click **Extensions → Apps Script**.

---

## Step 2: Paste the Script & Set Your Staff PIN (2 Minutes)
1. Delete the default empty function and paste all code from [`Admissions_Google_Apps_Script.gs`](file:///c:/Users/Dell/Desktop/Hugs%20and%20Giggles%20Pre%20School/Admissions/Admissions_Google_Apps_Script.gs). Click **Save** (`Ctrl + S`).
2. Set your private **Staff PIN** (so only you/staff can unlock the dashboard from any PC):
   - In Apps Script left sidebar → **Project Settings (gear ⚙️) → Script Properties → Add script property**:
     - **Property:** `STAFF_PIN`
     - **Value:** *(choose a 4–6 digit PIN, e.g. `4829` — if skipped, default is `2027`)*
   - *(Optional — if using the parent AI assistant later, you can also add `GEMINI_API_KEY` here.)*
3. Go back to **Editor (`< >`)**, select **`setupSheets`** in the top toolbar dropdown, and click **Run** (approve permissions once).
   - Check your Google Sheet: **`Admissions_Data`**, **`Summary_Dashboard`**, and **`Launch_Checklist`** tabs are created automatically with all Inquiry + Follow-Up 1/2/3 columns!

---

## Step 3: Deploy as Web App (1 Minute)
1. Click **Deploy → New deployment → Type: Web app**.
2. Set **Execute as:** `Me (hugsandgigglesahmd@gmail.com)` and **Who has access:** `Anyone` *(your `STAFF_PIN` protects all data inside the script)*.
3. Click **Deploy** and copy the **Web app URL** (`https://script.google.com/macros/s/.../exec`).

---

## Step 4: Connect & Host So It Works From Any PC or Phone (2 Minutes)
1. Open [`H&G_Staff_Inquiry_Desk.html`](file:///c:/Users/Dell/Desktop/Hugs%20and%20Giggles%20Pre%20School/Admissions/H&G_Staff_Inquiry_Desk.html) in Chrome/Edge.
2. Click **⚙️ Connect**, paste your **Web App URL** + your **Staff PIN**, and click **Save, Verify PIN & Sync**.
3. **To open from ANY PC or Phone (Bookmark Link):**
   - **Pro Tip:** Tell Antigravity `"Lock my Admission Apps Script URL into H&G_Staff_Inquiry_Desk.html"` once you copy your Web App URL — I will embed the URL directly into the file (without your PIN!).
   - Double-click **`Upload_to_GitHub.bat`** to sync to GitHub.
   - In your GitHub repo (`PopeyeTheSailorMan-IND/HugsAndGigglesPreSchool`) → **Settings → Pages → Branch: `main` / `/ (root)` → Save**.
   - Your private Staff Desk link will be live at:
     `https://popeyethesailorman-ind.github.io/HugsAndGigglesPreSchool/Admissions/H%26G_Staff_Inquiry_Desk.html`
   - Bookmark it on your **office PC, home laptop, and mobile phone**! Every device asks for your **Staff PIN** and syncs to the exact same **`H&G Admissions 2027-28`** Google Sheet.
4. **Offline Safety on Office PC:** Even without internet, opening the local `H&G_Staff_Inquiry_Desk.html` file lets you enter enquiries, save locally, download **Excel/CSV**, and click **🔄 Sync** once back online.
