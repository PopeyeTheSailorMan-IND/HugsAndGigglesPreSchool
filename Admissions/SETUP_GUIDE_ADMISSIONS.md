# Hugs and Giggles — Staff Inquiry Desk Setup Guide (Netlify + Master Google Sheet)

Your **Staff Inquiry & Follow-Up Desk** connects directly to your live **`H&G Admissions & Finance 2027-28`** Master Google Sheet (`hugsandgigglesahmd@gmail.com`) — **₹0/month** — using a separate **6-digit `STAFF_PIN`** that keeps all Finance, Fees, Expenses, Salaries & Cash tabs **completely blocked on Google's server**.

---

## Step 1: Update Your Live Master Google Sheet Script (3 Minutes)
1. Open your live **`H&G Admissions & Finance 2027-28`** Google Sheet under **`hugsandgigglesahmd@gmail.com`**.
2. Click **Extensions → Apps Script**.
3. Replace the code with the full upgraded [`Finance_Google_Apps_Script.gs`](file:///c:/Users/Dell/Desktop/Hugs%20and%20Giggles%20Pre%20School/Finance_ERP/Finance_Google_Apps_Script.gs) and click **Save (`Ctrl + S`)**.
4. Open **Project Settings (⚙️ gear icon on left) → Script Properties** and add/verify:
   - **`FOUNDER_PIN`** = your private **6-digit Founder PIN** *(full access in `H&G_Finance_Suite.html`)*
   - **`STAFF_PIN`** = a **DIFFERENT 6-digit Receptionist PIN** *(Admissions & Follow-Ups ONLY!)*
   - **`TELEGRAM_BOT_TOKEN`** = copy from your Social Media Google Sheet's Script Properties *(reuses `@hugsandgiggles_bot`)*
   - **`TELEGRAM_CHAT_ID`** = copy from your Social Media Google Sheet's Script Properties *(or run `findAndSaveTelegramChatId`)*
5. Go back to **Editor (`< >`)**, choose each function below in the top dropdown and click **Run** once:
   - **`rebuildAdmSummaryDashboard`** → upgrades `Summary_Dashboard` with KPIs, Conversion %, Program-wise, Status-wise & Lead Source-wise counts.
   - **`testTelegramPing`** → confirms your phone receives the Telegram alert.
   - **`installDailyAdmissionsSummaryTrigger`** → turns on the automatic **daily 7:00 PM IST** summary (Telegram + Email).
6. Click **Deploy → Manage deployments → Edit (pencil) → Version: New version → Deploy**.
   - *(This keeps your **exact same Web App URL** — no need to copy-paste URLs again!)*

---

## Step 2: Host on a Separate Private Netlify Link (60 Seconds)
> **Privacy Rule:** Keep this **100% separate** from your main school website (`public_site/`).

1. Sign in to **Netlify** (same account as your school website).
2. Go to **Sites → Add new site → Deploy manually**.
3. Drag and drop the folder **`Admissions/Staff_Desk_Netlify/`** *(contains `index.html`, `logo_top_noR.png`, `robots.txt`, `_headers` — already pre-connected to your live Web App URL, with **zero PIN stored inside** and Google search indexing blocked via `noindex`)*.
4. Optional: Rename the site under **Site configuration → Change site name** (e.g., `hg-reception-desk.netlify.app`).
5. Bookmark that link on the **reception Laptop/PC** (and any staff device later). Share **only** that link + the **6-digit `STAFF_PIN`** — never share the Google Sheet itself or your `FOUNDER_PIN`!

---

## Step 3: Daily Floor Routine (Physical Form + Digital Desk)
1. **Walk-in Parent:** Fills the printed A5 Inquiry Form ([Hugs_and_Giggles_Parent_Inquiry_Form_A4_2Up.pdf](file:///c:/Users/Dell/Desktop/Hugs%20and%20Giggles%20Pre%20School/Forms/Hugs_and_Giggles_Parent_Inquiry_Form_A4_2Up.pdf)).
2. **Same Moment (~60 sec):** Receptionist opens the bookmarked Staff Desk → types details → clicks **`Save Inquiry`** → writes the `Inquiry No.` (e.g. `HG-INQ-001`) on the top-right of the paper slip with a ✅ tick!
   - **You get an instant Telegram alert** on your phone.
   - The lead appears **live** inside your **`H&G_Finance_Suite.html` → `Admissions Pipeline`**.
3. **1-Tap WhatsApp:** Receptionist clicks the row's **WhatsApp** button to send a warm thank-you message / location pin right away.
4. **Offline Safety:** If school Wi-Fi drops, click **`Work Offline`** (or open [`H&G_Staff_Inquiry_Desk.html`](file:///c:/Users/Dell/Desktop/Hugs%20and%20Giggles%20Pre%20School/Admissions/H&G_Staff_Inquiry_Desk.html) locally). When Wi-Fi returns, click **`🔄 Sync`** — all pending slips upload in one batch and send **one** consolidated Telegram summary.
5. **7:00 PM Closing Check:** Check your automatic **7:00 PM Telegram Daily Admissions Pulse** against today's paper slips!

---

## When a Receptionist Leaves (20-Second Lockout)
Open Apps Script → **Project Settings → Script Properties → change `STAFF_PIN`** to a new 6-digit PIN → **Save**. Old access stops immediately; zero data is lost and your `FOUNDER_PIN` is unaffected.
