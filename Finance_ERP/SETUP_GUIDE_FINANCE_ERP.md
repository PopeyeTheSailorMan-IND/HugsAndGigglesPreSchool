# Hugs and Giggles — All-in-One Finance, Fees, Accounting & Admissions Setup Guide (₹0/Month)

This software brings **Admissions, Fees (with Early-Bird + Custom Discounts), Pre-Launch & Operating Expenses, Staff Salaries, Capital/Partner Ledger, and Accounting/P&L** under **one roof** — at **₹0/month cost**!

You can use [`H&G_Finance_Suite.html`](file:///c:/Users/Dell/Desktop/Hugs%20and%20Giggles%20Pre%20School/Finance_ERP/H&G_Finance_Suite.html) **immediately on your PC** even before connecting Google Sheets, and connect Google Sheets in 5 minutes whenever you want cloud sync across your phone and laptop.

---

## Option A: Start Using Immediately on Your PC (10 Seconds)
1. Double-click [`H&G_Finance_Suite.html`](file:///c:/Users/Dell/Desktop/Hugs%20and%20Giggles%20Pre%20School/Finance_ERP/H&G_Finance_Suite.html) to open it in Chrome or Edge.
2. Enter the default Founder PIN: **`2027`** (you can change it in **📈 Accounting, P&L & Setup → Settings**).
3. Start entering:
   - **Pre-Launch Expenses** (`🧾 Expenses & Pre-Launch`) — banner, carpentry, deposit, toys, printing, etc.
   - **Capital Introduced** (`👩‍🏫 Salaries & Capital`) — money you put into the school bank or cash drawer.
   - **Inquiries, Admissions, Custom Discounts & Fee Receipts** (`🎓 Admissions` and `💰 Fees & Receipts`).
4. Click **💾 Backup** once a week to save a `.json` backup copy on your PC/pendrive.

---

## Option B: Connect to Google Sheets & Access From Anywhere (5 Minutes)

> **Tip:** This uses the **exact same `Admissions_Data` format** as the Staff Inquiry Desk, so you can create **one single master Google Sheet** for everything!

### Step 1: Create Master Google Sheet (`hugsandgigglesahmd@gmail.com`)
1. Sign in to Google Sheets (`https://sheets.google.com`) with **`hugsandgigglesahmd@gmail.com`**.
2. Create a blank spreadsheet named: **`H&G Admissions & Finance 2027-28`** *(or open your existing `H&G Admissions 2027-28` sheet)*.
3. Click **Extensions → Apps Script**.

### Step 2: Paste the Unified Script & Set Your PIN
1. Delete any empty code inside Apps Script and paste the entire contents of [`Finance_Google_Apps_Script.gs`](file:///c:/Users/Dell/Desktop/Hugs%20and%20Giggles%20Pre%20School/Finance_ERP/Finance_Google_Apps_Script.gs).
2. Click **Save** (`Ctrl + S`).
3. Click **Project Settings (⚙️ gear icon on left) → Script Properties → Add script property**:
   - **Property:** `FOUNDER_PIN`
   - **Value:** Your private 4–6 digit PIN (e.g. `4829`; if skipped, default is `2027`).
4. Go back to **Editor (`< >`)**, choose **`setupAllSheets`** in the top toolbar dropdown, and click **Run** (approve permissions once when Google asks).
   - Check your Google Sheet: it automatically creates **`Admissions_Data`**, **`Students_Fees`**, **`Fee_Receipts`**, **`Expenses_Ledger`**, **`Salaries_Staff`**, **`Capital_Accounts`**, **`Accounting_Summary`**, **`Finance_Settings`**, **`Summary_Dashboard`**, and **`Launch_Checklist`**!

### Step 3: Deploy as Web App
1. Click **Deploy → New deployment → Type: Web app**.
2. Set **Execute as:** `Me (hugsandgigglesahmd@gmail.com)` and **Who has access:** `Anyone` *(your `FOUNDER_PIN` protects all data inside the script)*.
3. Click **Deploy** and copy the **Web app URL** (`https://script.google.com/macros/s/.../exec`).

### Step 4: Connect Your App & Use on Phone / Laptop
1. Open [`H&G_Finance_Suite.html`](file:///c:/Users/Dell/Desktop/Hugs%20and%20Giggles%20Pre%20School/Finance_ERP/H&G_Finance_Suite.html) → go to **📈 Accounting, P&L & Setup**.
2. Under **Google Sheet Cloud Sync**, paste your **Web App URL** and **PIN**, then click **🔗 Save & Sync with Google Sheet**.
3. To open from your **mobile phone or any laptop**, double-click **`Upload_to_GitHub.bat`** in your main folder and enable GitHub Pages — your private link will be:
   `https://popeyethesailorman-ind.github.io/HugsAndGigglesPreSchool/Finance_ERP/H%26G_Finance_Suite.html`

---

## Moving From Proprietorship → Partnership or Adding GST Later
Go to **📈 Accounting, P&L & Setup → Entity, Partnership & Tax (GST) Settings**:
- **Add Partner:** Change Entity Type to `Partnership` and type partner names comma-separated (e.g., `Harsha Lakhani, Partner Name`). Every future expense and capital entry lets you track who paid/invested what.
- **Enable GST Later:** Switch GST Status to `GST Enabled`, add your `GSTIN`, and click **Save Settings** — GST fields unlock automatically on new receipts and expenses without touching past entries.
- **Year-End CA Filing:** Click **📥 CA Excel Pack** in the top bar anytime to download clean CSV sheets for Receipts, Expenses, Salaries, and Capital.
