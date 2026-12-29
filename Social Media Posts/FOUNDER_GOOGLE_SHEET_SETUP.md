# Founder's Google Sheet Setup Guide (Zero Coding • 3 Minutes)

This guide puts **every Hugs and Giggles social media caption + hashtags + Alt Text** right inside a clean **Google Sheet** so **Harsha ma'am (Founder)** can open it on her phone, copy any caption in 1 tap, and paste straight into Instagram, Facebook, or WhatsApp!

---

## Method 1 — 60-Second Setup (Easiest Right Now!)
1. Sign in to **`hugsandgigglesahmd@gmail.com`** and open [Google Sheets](https://sheets.new).
2. Name the sheet: **`H&G Social Media Captions`**.
3. Click **`File` → `Import` → `Upload`** → pick **`Social_Media_Captions_Sheet.csv`** (inside `Social Media Posts/`).
4. Choose **`Replace current sheet`** → **`Import data`**.
5. *(Recommended styling)* Click Row 1 → make it **Bold**, fill **Dark Blue `#0D2B6B`**, text **White**, and click **`View` → `Freeze` → `1 row`**.
6. Click **`Share`** (top right) → add the **Founder's Google email** (set as **Editor** so she can change `Status` from `Ready to Post` → `Posted` right from her phone!).

---

## Method 2 — 1-Click Auto-Sync Forever *(Recommended!)*
Do this **once** and you never have to re-import CSVs again:

1. In your **`H&G Social Media Captions`** Google Sheet, click **`Extensions` → `Apps Script`**.
2. Delete any default code shown there, then copy-paste everything from **`Social_Media_Google_Apps_Script.gs`** (inside `Social Media Posts/`).
3. Click the **Save icon** (`Ctrl + S`).
4. Select **`setupSocialSheet`** in the top toolbar dropdown and click **`Run`** once (click *Allow* when Google asks permission for your own account).
5. Click **`Deploy` → `New deployment`**.
   - Select type (gear icon): **`Web app`**
   - Execute as: **`Me (hugsandgigglesahmd@gmail.com)`**
   - Who has access: **`Anyone`**
   - Click **`Deploy`** and copy the **`Web app URL`** (`https://script.google.com/macros/s/.../exec`).
6. Open **`Social_Media_Library.html`** on your PC → click **`☁ Sync to Google Sheet`** → paste the URL → click **`Save URL & Sync All Posts Now`**.

Done! Whenever we create a new poster, you just click **1 button** and it appears on the founder's phone instantly (and if she already marked a post as **`Posted`** on her phone, the sync safely keeps it as `Posted`!).

---

## How the Founder Uses It on Her Phone (10 Seconds!)
1. Open the **Google Sheets app** on her phone → tap **`H&G Social Media Captions`**.
2. Swipe to the post row (e.g. `Free Admission Kit`, `Founder Launch`, `Early-Bird Offer`).
3. Tap the **`IG_FB_Caption_With_Hashtags`** cell → tap **Copy**.
4. Open **Instagram** → upload the poster image (received on WhatsApp) → **Paste** caption!
5. *(Bonus Reach Tip!)* On the Instagram post screen, tap **More options / Advanced settings → Write Alt Text** and paste the **`IG_Alt_Text`** cell — this helps Instagram show our post in parent searches!
6. Back in Google Sheets, change the **`Status`** dropdown to **`Posted`**.

---

## Files Inside `Social Media Posts/`
| File | Purpose |
| :--- | :--- |
| `Social_Media_Library.html` | Visual PC dashboard (thumbnails, 1-click Copy, Send to Founder WhatsApp, status tracking) |
| `social_media_data.js` | Master data powering the library (auto-updated whenever a new poster is created) |
| `Social_Media_Captions_Sheet.csv` | UTF-8 Excel/Google-Sheets-ready file (Gujarati + ₹ + emojis preserved cleanly!) |
| `Social_Media_Google_Apps_Script.gs` | Optional free 1-click Google Sheet sync script |
| `FOUNDER_GOOGLE_SHEET_SETUP.md` | This guide |
