# Hugs and Giggles® — Master Project Tracker

> **Single Source of Truth:** Updated automatically whenever decisions change, files are created, or milestones are completed.  
> **Last Updated:** 10 Dec 2026  
> **Current Phase:** Phase 1 — Launch Sprint (Target: Ready for 15 Dec 2026 Admissions Push)

---

## 1. Quick Snapshot (Read This First!)
- **What is done:** Brand Guide, 3-Phase Scope of Work, Transparent Logo & WhatsApp DP, DIY `Poster_Maker.html`, Launch Poster Pack (needs `Hall 2, 2nd Floor` text update before printing), Project Tracker setup, **Parent Inquiry Form PDF**, **Parent Admission Form PDF**, and **Fees Receipt PDF**.
- **What we are doing right now:** Moving forward on **Option A — Branded H&G Admission Web Form → Google Apps Script → Google Sheet** & updating Launch Poster Pack to **`Hall 2, 2nd Floor`**.
- **Important recent change (10 Dec 2026):** Campus address updated to **`Hall 2, 2nd Floor, Parthiv Prime, Opp. Kasindra Gate, Kasindra, Ahmedabad – 382210`** across all workspace files & forms.

---

## 2. Locked Official Details & Decisions
| Item | Confirmed Value |
| :--- | :--- |
| **School Name** | Hugs and Giggles® (H&G) — Pre-Primary School & Day Care Facility |
| **Programs** | Playgroup • Nursery • Junior KG • Senior KG • Day Care |
| **Timings** | School: `8:30 AM – 12:30 PM` \| Day Care: `8:30 AM – 6:30 PM` |
| **Campus Address** | `Hall 2, 2nd Floor, Parthiv Prime, Opp. Kasindra Gate, Kasindra, Ahmedabad – 382210` *(updated 10 Dec 2026)* |
| **Phone / WhatsApp** | `+91 85117 41151` (`8511741151`) |
| **Official School Gmail** | `hugsandgigglesahmd@gmail.com` *(locked 10 Dec 2026)* |
| **Annual Fee Structure** | **Play Group:** ₹25,000 (`10k / 8k / 7k`) • **Nursery:** ₹27,000 (`10k / 8k / 9k`) • **Junior KG:** ₹28,000 (`10k / 8k / 10k`) • **Senior KG:** ₹30,000 (`10k / 8k / 12k`) *(Includes Admission Fee, Kit, Uniform, Bag, Stationery & Field Trips; Day Care separate)* |
| **Admission Form Architecture** | **Option A:** Mobile-First Branded H&G Web Form → Google Apps Script → Google Sheet + Instant Email/WhatsApp Alert |
| **Physical Print Stationery** | **Inquiry Form** (2-up Upper & Lower A5 Landscape on A4, double-sided, `Academic Year: 2027–28`, separate Father's & Mother's Name lines) • **Admission Form** (A4 both sides, `Academic Year: 2027–28`, 3 photos, safety/rules/checklist) • **Fees Receipt** (2-up A4 carbon-paper format, `Academic Year: 2027–28`, 3 instalments + Day Care, Cash/UPI/Cheque, manual receipt no.) |
| **Project Tracking Method** | `PROJECT_TRACKER.md` (single source of truth) + `Launch_Checklist` tab in the School Google Sheet |
| **Key Dates** | Admissions Push: After 15 Dec 2026 \| Classes Start: ~March 2027 (AY 2027–28) |

---

## 3. What Has Been Done ✅

### Printable Forms & Stationery (Physical Print)
- [x] **Parent Inquiry Form (2-Up Upper & Lower Landscape on A4, Both Sides):** `Forms/Hugs_and_Giggles_Parent_Inquiry_Form_A4_2Up.pdf` *(source: `Forms/Hugs_and_Giggles_Parent_Inquiry_Form.html`)*
- [x] **Parent Admission Form (A4 Portrait, Both Sides):** `Forms/Hugs_and_Giggles_Parent_Admission_Form_A4.pdf` *(source: `Forms/Hugs_and_Giggles_Parent_Admission_Form.html`)*
- [x] **Fees Receipt (2-Up Upper & Lower on A4, Carbon-Paper Format):** `Forms/Hugs_and_Giggles_Fees_Receipt_A4_2Up.pdf` *(source: `Forms/Hugs_and_Giggles_Fees_Receipt.html`)*

### Brand & Strategy
- [x] Brand Identity & Colors locked in `BRAND_GUIDE.md` (updated to `Hall 2, 2nd Floor` & `hugsandgigglesahmd@gmail.com`)
- [x] Workspace AI Rules configured in `.agents/rules/hugs_and_giggles_brand.md` (auto-reads & updates this tracker)
- [x] Complete 3-Phase Roadmap documented in `Hugs_and_Giggles_Scope_of_Work.pdf` *(note: PDF still displays "First Floor")*
- [x] Master Project Tracker created (`PROJECT_TRACKER.md`) + Visual Dashboard (`Project_Dashboard.html`)

### Design Assets & Tools
- [x] Transparent Logo extracted: `Designing/Launch_Poster_Pack_Antigravity/Logo_Transparent.png`
- [x] WhatsApp / Social DP created: `Designing/Launch_Poster_Pack_Antigravity/Logo_WhatsApp_DP_1024x1024.png`
- [x] DIY Browser Poster Maker built: `Poster_Maker.html` *(address updated to `Hall 2, 2nd Floor`)*
- [x] Initial Launch Poster Pack generated in `Designing/Launch_Poster_Pack_Antigravity/`:
  - `Admissions_Open_Detailed_1080x1350.png` *(needs `Hall 2, 2nd Floor` update)*
  - `Day_Care_Facility_Poster_1080x1350.png` *(needs `Hall 2, 2nd Floor` update)*
  - `Day_Care_Facility_Status_1080x1920.png` *(needs `Hall 2, 2nd Floor` update)*
  - `Hugs_and_Giggles_Print_Flyer_A5.pdf` *(needs `Hall 2, 2nd Floor` update before printing)*
  - `Hugs_and_Giggles_Gate_Standee_2x5ft.pdf` *(needs `Hall 2, 2nd Floor` update before printing)*

---

## 4. What Needs To Be Done Next ⏳

### Priority 1A — Printable Physical Forms & Fees Receipt
- [x] **Parent Inquiry Form (Print PDF — 2 per A4 Upper & Lower Landscape, Both Sides)** → Completed in `Forms/Hugs_and_Giggles_Parent_Inquiry_Form_A4_2Up.pdf`
- [x] **Parent Admission Form (Print PDF — A4 Both Sides)** → Completed in `Forms/Hugs_and_Giggles_Parent_Admission_Form_A4.pdf`
- [x] **Fees Receipt (Print PDF — 2 per A4, Carbon-Paper Format)** → Completed in `Forms/Hugs_and_Giggles_Fees_Receipt_A4_2Up.pdf`

### Priority 1B — Digital Admission Form + Google Worksheet (Active)
- [ ] **Step 1:** Create Google Sheet `H&G Admissions 2027-28` under `hugsandgigglesahmd@gmail.com` with 3 tabs:
  - `Admissions_Data` (form submissions + Lead Status & Follow-up columns)
  - `Summary_Dashboard` (auto-counts by Program & Status)
  - `Launch_Checklist` (mobile-friendly task tracker matching this file)
- [ ] **Step 2:** Build Mobile-First Branded H&G Admission Web Form (using `Hall 2, 2nd Floor` address, logo, colors, age hints, and consent checkboxes)
- [ ] **Step 3:** Connect Form → Google Sheet via Google Apps Script + instant email alert to `hugsandgigglesahmd@gmail.com` + 1-tap WhatsApp confirmation (`+91 85117 41151`)
- [ ] **Step 4:** Test with sample entries & generate printable QR code (for flyers, standees, and reception desk)

### Priority 2 — Fix "Hall 2, 2nd Floor" Address in Printed/Visual Assets (Before Printing!)
- [ ] Regenerate Launch Poster Pack PNGs & PDFs (`Admissions_Open_Detailed_1080x1350.png`, `Day_Care_Facility_Poster_1080x1350.png`, `Day_Care_Facility_Status_1080x1920.png`, `Hugs_and_Giggles_Print_Flyer_A5.pdf`, `Hugs_and_Giggles_Gate_Standee_2x5ft.pdf`) with **`Hall 2, 2nd Floor, Parthiv Prime`** (and embed the new Admission Form QR code if desired)
- [ ] Update `Hugs_and_Giggles_Scope_of_Work.pdf` if needed for sharing

### Priority 3 — Remaining Phase 1 Launch Items (Target: 15 Dec 2026)
- [ ] Build **School Website v1** (mobile-first landing page with Programs, Day Care safety block, Kasindra Google Map, WhatsApp CTA, and Admission Form integrated)
- [ ] Set up **Google Business Profile** under `hugsandgigglesahmd@gmail.com` (pinned at Hall 2, 2nd Floor, Parthiv Prime, Opp. Kasindra Gate)
- [ ] Convert `+91 85117 41151` to **WhatsApp Business** with Program Catalog + 3 saved Quick Replies (Welcome + Map Pin + Visit Timings, Fee Details, Day Care Safety)

### Phase 2 — Lead Growth (16 Dec 2026 – Jan 2027)
- [ ] 30-Day Social Media Content Calendar + 6 phone-shot Reels scripts
- [ ] Festival & Offer Posters (New Year, Uttarayan, Republic Day, Early-Bird Admissions)
- [ ] Local Meta Ads Playbook (3–5 km around Kasindra Gate)
- [ ] Website v2 update with real classroom/campus photos

### Phase 3 — School App & Operations (Jan – Feb 2027)
- [ ] Branded H&G School App (PWA Web App: Parent view + Simple Admin/Teacher Panel synced with Google Sheets)
- [ ] Optional Google Play Store Android wrapper
- [ ] Dry run & training with teachers before March 2027 launch

---

## 5. Pending Decisions / Inputs Needed From You
1. **Age Cut-offs (NEP 2020 / Gujarat):** Confirm exact minimum age per program (e.g., Playgroup 2+, Nursery 3+, Jr KG 4+, Sr KG 5+) to display on the Admission Form.
2. **Early-Bird / Founding Batch Offer:** Confirm whether to highlight any fee discount/offer on the form & updated posters.
3. **Extra Admission Form Fields:** Confirm if you want Transport/Van inquiry, Day Care meal/nap preference, or document checklist acknowledgment included.

---

## 6. Decision & Change Log
- **10 Dec 2026:** Created `PROJECT_TRACKER.md` as single source of truth + `Project_Dashboard.html` visual tracker; added `Launch_Checklist` tab plan for Google Sheets.
- **10 Dec 2026:** Confirmed official School Gmail: `hugsandgigglesahmd@gmail.com`.
- **10 Dec 2026:** Updated campus address from *First Floor* to **`2nd Floor, Parthiv Prime, Opp. Kasindra Gate, Kasindra, Ahmedabad – 382210`** in `BRAND_GUIDE.md`, `.agents/rules/hugs_and_giggles_brand.md`, and `Poster_Maker.html`. Flagged Launch Poster Pack PNGs/PDFs for regeneration before printing.
- **10 Dec 2026:** Selected **Option A** for Admission Form (Branded H&G Web Form → Google Apps Script → Google Sheet).
- **10 Dec 2026:** Started designing **Physical Printable Forms**: Parent Inquiry Form (2-up A5 on A4 landscape, front & back), Parent Admission Form (A4 double-sided), and Fees Receipt.
- **10 Dec 2026:** Updated **Parent Inquiry Form** (`Forms/Hugs_and_Giggles_Parent_Inquiry_Form_A4_2Up.pdf`) to **Upper & Lower Landscape** layout (2 A5 landscape forms stacked vertically on A4 with horizontal tear line).
- **10 Dec 2026:** Updated campus address everywhere to **`Hall 2, 2nd Floor, Parthiv Prime, Opp. Kasindra Gate, Kasindra, Ahmedabad – 382210`**, logged Annual Fee Structure (PG ₹25k, Nur ₹27k, Jr KG ₹28k, Sr KG ₹30k in 3 instalments), and created **Fees Receipt PDF** (`Forms/Hugs_and_Giggles_Fees_Receipt_A4_2Up.pdf`).
- **10 Dec 2026:** Updated **Parent Inquiry Form** (`Forms/Hugs_and_Giggles_Parent_Inquiry_Form_A4_2Up.pdf`): printed `Academic Year: 2027–28`, added separate lines for Father's Name & Mother's Name, and removed the back-page print instruction footer line.
- **10 Dec 2026:** Updated **Parent Admission Form** (`Forms/Hugs_and_Giggles_Parent_Admission_Form_A4.pdf`) header to print `Academic Year: 2027–28`.
- **10 Dec 2026:** Updated **Fees Receipt** (`Forms/Hugs_and_Giggles_Fees_Receipt_A4_2Up.pdf`) to print `Academic Year: 2027–28` and removed the bottom carbon-paper print instruction line.
