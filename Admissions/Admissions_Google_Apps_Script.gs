/**
 * Hugs and Giggles® — 24/7 AI Receptionist & Admissions Google Apps Script
 * --------------------------------------------------------------------------
 * School: Hugs and Giggles® Pre-Primary School & Day Care Facility
 * Address: Hall 2, 2nd Floor, Parthiv Prime, Opp. Kasindra Gate, Kasindra, Ahmedabad – 382210
 * Phone / WhatsApp: +91 85117 41151 | Email: hugsandgigglesahmd@gmail.com
 *
 * SETUP:
 * 1. Create Google Sheet "H&G Admissions 2027-28" under hugsandgigglesahmd@gmail.com
 * 2. Extensions → Apps Script → paste this code → Save.
 * 3. (Optional for free-form AI Chat) Project Settings → Script Properties → Add:
 *      GEMINI_API_KEY = <your free Google AI Studio key>
 * 4. Select "setupSheets" and click Run once (approve permissions).
 * 5. Deploy → New deployment → Web app → Execute as: Me | Who has access: Anyone.
 */

const ADM_CONFIG = {
  DATA_SHEET: 'Admissions_Data',
  SUMMARY_SHEET: 'Summary_Dashboard',
  CHECKLIST_SHEET: 'Launch_Checklist',
  SCHOOL_EMAIL: 'hugsandgigglesahmd@gmail.com',
  SEND_EMAIL_ALERTS: true,
  GEMINI_MODELS: ['gemini-3.8-flash', 'gemini-4-hydrogen', 'gemini-2.5-flash']
};

const ADM_HEADERS = [
  'Lead ID',
  'Submitted Date & Time',
  'Child Name',
  'Child DOB',
  'NEP Eligible Program (AY 2027-28)',
  'Program Applying For',
  'Day Care Needed?',
  'Father Name',
  'Mother Name',
  'Mobile / WhatsApp',
  '1-Tap WhatsApp Link',
  'Residential Area / Society',
  'Transport / Van Needed?',
  'Preferred Visit Slot',
  'Early-Bird ₹2,000 OFF Eligible?',
  'Lead Source',
  'Parent Notes / Questions',
  'Lead Status',
  'Follow-Up Due Date',
  'Follow-Up Notes'
];

function setupSheets() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  ensureAdmissionsSheet_(ss);
  ensureSummarySheet_(ss);
  ensureChecklistSheet_(ss);
  SpreadsheetApp.flush();
  return { ok: true, message: 'All 3 tabs (Admissions_Data, Summary_Dashboard, Launch_Checklist) initialized!' };
}

function doGet(e) {
  try {
    const action = (e && e.parameter && e.parameter.action) ? e.parameter.action : 'health';
    if (action === 'list') {
      return jsonOut_({ ok: true, leads: listLeads_() });
    }
    return jsonOut_({
      ok: true,
      app: 'Hugs and Giggles® Admissions & AI Receptionist',
      academicYear: '2027-28',
      school: 'Hugs and Giggles® Pre-Primary School & Day Care'
    });
  } catch (err) {
    return jsonOut_({ ok: false, error: err.message });
  }
}

function doPost(e) {
  try {
    const raw = (e && e.postData && e.postData.contents) ? e.postData.contents : '{}';
    const body = JSON.parse(raw);
    const action = body.action || 'submit_inquiry';

    if (action === 'submit_inquiry') {
      return jsonOut_(handleSubmitInquiry_(body));
    }
    if (action === 'ask_ai') {
      return jsonOut_(handleAskAI_(body));
    }
    if (action === 'setup') {
      return jsonOut_(setupSheets());
    }
    return jsonOut_({ ok: false, error: 'Unknown action: ' + action });
  } catch (err) {
    return jsonOut_({ ok: false, error: err.message || String(err) });
  }
}

function handleSubmitInquiry_(body) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ensureAdmissionsSheet_(ss);
  ensureSummarySheet_(ss);
  ensureChecklistSheet_(ss);

  const tz = Session.getScriptTimeZone() || 'Asia/Kolkata';
  const now = new Date();
  const followUpDue = new Date(now.getTime() + 24 * 60 * 60 * 1000); // +24 hours

  const rowIdx = Math.max(1, sheet.getLastRow());
  const leadId = 'HG-ADM-' + String(rowIdx).padStart(3, '0');

  const phoneClean = cleanPhone_(body.mobile || body.phone || '');
  const waLink = phoneClean.length === 10 ? ('https://wa.me/91' + phoneClean) : '';
  const applyingFor = body.programApplying || body.eligibleProgram || 'Not Specified';
  const isPrePrimary = ['Playgroup', 'Nursery', 'Junior KG', 'Senior KG'].some(p => applyingFor.indexOf(p) !== -1);
  const earlyBird = isPrePrimary ? 'Yes (₹2,000 OFF till 28 Feb 2027)' : 'Day Care Only (Not Applicable)';

  const row = [
    leadId,
    Utilities.formatDate(now, tz, 'dd MMM yyyy, hh:mm a'),
    body.childName || '',
    body.childDob || '',
    body.eligibleProgram || '',
    applyingFor,
    body.dayCareNeeded || 'No',
    body.fatherName || '',
    body.motherName || '',
    phoneClean || (body.mobile || ''),
    waLink,
    body.area || '',
    body.transportNeeded || 'No',
    body.visitSlot || 'Callback First',
    earlyBird,
    body.leadSource || 'Online Admission Assistant',
    body.notes || '',
    'New Inquiry',
    Utilities.formatDate(followUpDue, tz, 'dd MMM yyyy'),
    ''
  ];

  sheet.appendRow(row);
  const lastRow = sheet.getLastRow();
  sheet.getRange(lastRow, 18).setBackground('#FEF9C3').setFontColor('#854D0E').setFontWeight('bold');

  if (ADM_CONFIG.SEND_EMAIL_ALERTS) {
    sendLeadAlertEmail_({
      leadId: leadId,
      childName: body.childName || '',
      childDob: body.childDob || '',
      eligibleProgram: body.eligibleProgram || '',
      applyingFor: applyingFor,
      dayCareNeeded: body.dayCareNeeded || 'No',
      fatherName: body.fatherName || '',
      motherName: body.motherName || '',
      phone: phoneClean || (body.mobile || ''),
      waLink: waLink,
      area: body.area || '',
      transportNeeded: body.transportNeeded || 'No',
      visitSlot: body.visitSlot || '',
      notes: body.notes || ''
    });
  }

  return {
    ok: true,
    leadId: leadId,
    earlyBird: earlyBird,
    whatsappLink: waLink
  };
}

function handleAskAI_(body) {
  const question = String(body.question || '').trim();
  const lang = body.language === 'gu' ? 'Gujarati (gu)' : 'English';
  if (!question) throw new Error('Question is required.');

  const apiKey = PropertiesService.getScriptProperties().getProperty('GEMINI_API_KEY');
  if (!apiKey) {
    return { ok: false, fallbackRequired: true, error: 'GEMINI_API_KEY not configured in Script Properties.' };
  }

  const systemFacts = [
    'You are the warm, helpful 24/7 AI Admission Counselor for "Hugs and Giggles® Pre-Primary School & Day Care Facility".',
    'ONLY state verified facts below. Never invent facilities, discounts, or policies not listed.',
    '',
    'VERIFIED SCHOOL FACTS:',
    '- Motto: Play • Learn • Explore • Grow',
    '- Campus Address: Hall 2, 2nd Floor, Parthiv Prime, Opp. Kasindra Gate, Kasindra, Ahmedabad – 382210',
    '- Phone / WhatsApp: +91 85117 41151 | Official Email: hugsandgigglesahmd@gmail.com',
    '- Academic Launch: Admissions open now for AY 2027–28; classes start ~March 2027.',
    '- School Timings: 8:30 AM – 12:30 PM (Morning) | Day Care Timings: 8:30 AM – 6:30 PM',
    '- NEP 2020 / Gujarat Age Cut-off Date for AY 2027–28: 1st June, 2027:',
    '  * Playgroup (2–3 yrs): Born 02 Jun 2024 – 01 Jun 2025 | Annual Fee: ₹25,000 (3 instalments: ₹10k / ₹8k / ₹7k)',
    '  * Nursery (3–4 yrs): Born 02 Jun 2023 – 01 Jun 2024 | Annual Fee: ₹27,000 (3 instalments: ₹10k / ₹8k / ₹9k)',
    '  * Junior KG (4–5 yrs): Born 02 Jun 2022 – 01 Jun 2023 | Annual Fee: ₹28,000 (3 instalments: ₹10k / ₹8k / ₹10k)',
    '  * Senior KG (5–6 yrs): Born 02 Jun 2021 – 01 Jun 2022 | Annual Fee: ₹30,000 (3 instalments: ₹10k / ₹8k / ₹12k)',
    '  * Day Care: Minimum age 2+ years (not below 2 years). Day Care fee is separate from Pre-Primary school fee.',
    '- What Annual Pre-Primary Fee Includes: Admission Fee, Learning Kit, Uniform, School Bag, Stationery & Field Trips.',
    '- Early-Bird Offer: FLAT ₹2,000/- OFF per admission on Pre-Primary programs (Playgroup to Sr. KG) ONLY, valid till 28th Feb 2027 (not applicable to standalone Day Care).',
    '- Documents Needed at Admission: Child Birth Certificate copy, 3 Passport Photos of child + 1 photo each of Father & Mother, Parent Aadhar/ID copy, Medical/Allergy details if any.',
    '- Safety Highlights (2nd Floor Campus): CCTV monitoring, supervised entry/exit & authorized pick-up verification, child-safe soft mats & rounded corners, hygienic washrooms, caring trained staff.',
    '- For transport/van availability or custom Day Care meal/timing requests: politely invite the parent to submit the 30-second inquiry form right below on this page or message +91 85117 41151 so our coordinator confirms exact route/details.',
    '',
    'STYLE RULES:',
    '- Reply warmly in 3–5 short sentences or clean bullet points.',
    '- Preferred response language: ' + lang + ' (or match the parent\'s language if they write in Gujarati/Hinglish).',
    '- Always end with a gentle invitation to fill the inquiry form below or book a campus visit at Parthiv Prime, Kasindra.'
  ].join('\n');

  const payload = {
    contents: [{
      parts: [{ text: systemFacts + '\n\nParent Question: ' + question }]
    }],
    generationConfig: { temperature: 0.3, maxOutputTokens: 350 }
  };

  for (let i = 0; i < ADM_CONFIG.GEMINI_MODELS.length; i++) {
    const model = ADM_CONFIG.GEMINI_MODELS[i];
    const url = 'https://generativelanguage.googleapis.com/v1beta/models/' + model + ':generateContent';
    const resp = UrlFetchApp.fetch(url, {
      method: 'post',
      contentType: 'application/json',
      headers: { 'x-goog-api-key': apiKey },
      payload: JSON.stringify(payload),
      muteHttpExceptions: true
    });
    const code = resp.getResponseCode();
    if (code >= 200 && code < 300) {
      const parsed = JSON.parse(resp.getContentText());
      const answer = parsed.candidates && parsed.candidates[0] && parsed.candidates[0].content && parsed.candidates[0].content.parts
        ? parsed.candidates[0].content.parts.map(p => p.text || '').join('').trim()
        : '';
      if (answer) return { ok: true, answer: answer, model: model };
    }
    if (code === 401 || code === 403) break;
  }

  return { ok: false, fallbackRequired: true, error: 'AI temporarily unavailable' };
}

function sendLeadAlertEmail_(lead) {
  try {
    const subject = 'New Admission Inquiry (' + lead.leadId + '): ' + lead.childName + ' — ' + lead.applyingFor;
    const body = [
      'New Admission Inquiry received via Hugs and Giggles® 24/7 AI Assistant!',
      '',
      'Lead ID: ' + lead.leadId,
      'Child Name: ' + lead.childName,
      'Child DOB: ' + lead.childDob,
      'NEP Eligible Class: ' + lead.eligibleProgram,
      'Applying For: ' + lead.applyingFor,
      'Day Care Needed?: ' + lead.dayCareNeeded,
      'Father Name: ' + lead.fatherName,
      'Mother Name: ' + lead.motherName,
      'Mobile / WhatsApp: ' + lead.phone + ' (' + lead.waLink + ')',
      'Area / Society: ' + lead.area,
      'Transport Needed?: ' + lead.transportNeeded,
      'Preferred Visit Slot: ' + lead.visitSlot,
      'Notes: ' + lead.notes,
      '',
      'Remember the 24-Hour Follow-Up Rule: Reply/Call today and invite them to Hall 2, 2nd Floor, Parthiv Prime!'
    ].join('\n');
    MailApp.sendEmail(ADM_CONFIG.SCHOOL_EMAIL, subject, body);
  } catch (e) {
    // Ignore email quota errors so lead still saves cleanly
  }
}

function listLeads_() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ensureAdmissionsSheet_(ss);
  if (sheet.getLastRow() <= 1) return [];
  const rows = sheet.getRange(2, 1, sheet.getLastRow() - 1, ADM_HEADERS.length).getValues();
  return rows.map(r => ({
    leadId: r[0],
    submittedAt: r[1],
    childName: r[2],
    childDob: r[3],
    eligibleProgram: r[4],
    applyingFor: r[5],
    dayCareNeeded: r[6],
    fatherName: r[7],
    motherName: r[8],
    phone: String(r[9] || ''),
    waLink: r[10],
    area: r[11],
    transportNeeded: r[12],
    visitSlot: r[13],
    earlyBird: r[14],
    leadSource: r[15],
    notes: r[16],
    leadStatus: r[17],
    followUpDue: r[18],
    followUpNotes: r[19]
  }));
}

function ensureAdmissionsSheet_(ss) {
  let sheet = ss.getSheetByName(ADM_CONFIG.DATA_SHEET);
  if (!sheet) sheet = ss.insertSheet(ADM_CONFIG.DATA_SHEET);
  if (sheet.getLastRow() === 0) {
    sheet.appendRow(ADM_HEADERS);
    sheet.getRange(1, 1, 1, ADM_HEADERS.length)
      .setBackground('#0D2B6B')
      .setFontColor('#FFFFFF')
      .setFontWeight('bold')
      .setWrap(true);
    sheet.setFrozenRows(1);
    sheet.setColumnWidths(1, ADM_HEADERS.length, 150);
    sheet.setColumnWidth(17, 240);
    sheet.setColumnWidth(20, 220);
  }
  return sheet;
}

function ensureSummarySheet_(ss) {
  let summary = ss.getSheetByName(ADM_CONFIG.SUMMARY_SHEET);
  if (!summary) summary = ss.insertSheet(ADM_CONFIG.SUMMARY_SHEET);
  if (summary.getLastRow() === 0) {
    const d = ADM_CONFIG.DATA_SHEET;
    const rows = [
      ['Hugs and Giggles® — Admissions 2027–28 Dashboard', ''],
      ['Total Parent Inquiries', `=COUNTA(${d}!A2:A)`],
      ['Day Care Add-on Interest', `=COUNTIF(${d}!G2:G, "Yes*")`],
      ['Transport Inquiry Count', `=COUNTIF(${d}!M2:M, "Yes*")`],
      ['', ''],
      ['By Program Applying For', 'Count'],
      ['Playgroup (2–3 yrs)', `=COUNTIF(${d}!F2:F, "*Playgroup*")`],
      ['Nursery (3–4 yrs)', `=COUNTIF(${d}!F2:F, "*Nursery*")`],
      ['Junior KG (4–5 yrs)', `=COUNTIF(${d}!F2:F, "*Junior KG*")`],
      ['Senior KG (5–6 yrs)', `=COUNTIF(${d}!F2:F, "*Senior KG*")`],
      ['Day Care Only (2+ yrs)', `=COUNTIF(${d}!F2:F, "*Day Care*")`],
      ['', ''],
      ['By Lead Status', 'Count'],
      ['New Inquiry', `=COUNTIF(${d}!R2:R, "New Inquiry")`],
      ['Contacted', `=COUNTIF(${d}!R2:R, "Contacted")`],
      ['Visit Scheduled', `=COUNTIF(${d}!R2:R, "Visit Scheduled")`],
      ['Visited Campus', `=COUNTIF(${d}!R2:R, "Visited Campus")`],
      ['Admission Confirmed', `=COUNTIF(${d}!R2:R, "Admission Confirmed")`],
      ['Follow-Up Later', `=COUNTIF(${d}!R2:R, "Follow-Up Later")`]
    ];
    summary.getRange(1, 1, rows.length, 2).setValues(rows);
    summary.getRange(1, 1, 1, 2).setBackground('#0D2B6B').setFontColor('#FFFFFF').setFontWeight('bold');
    summary.getRange(6, 1, 1, 2).setBackground('#F97316').setFontColor('#FFFFFF').setFontWeight('bold');
    summary.getRange(13, 1, 1, 2).setBackground('#16A34A').setFontColor('#FFFFFF').setFontWeight('bold');
    summary.setColumnWidth(1, 260);
    summary.setColumnWidth(2, 120);
  }
  return summary;
}

function ensureChecklistSheet_(ss) {
  let check = ss.getSheetByName(ADM_CONFIG.CHECKLIST_SHEET);
  if (!check) check = ss.insertSheet(ADM_CONFIG.CHECKLIST_SHEET);
  if (check.getLastRow() === 0) {
    const rows = [
      ['Phase', 'Task', 'Owner', 'Status'],
      ['Phase 1', 'Google Sheet + AI Receptionist Web Form Connected', 'You + Antigravity', 'In Progress'],
      ['Phase 1', 'Generate & Print Admission QR Code for Flyers/Standee', 'You + Antigravity', 'Pending'],
      ['Phase 1', 'Regenerate Launch Posters & Gate Standee with Hall 2, 2nd Floor', 'Antigravity', 'Pending'],
      ['Phase 1', 'Google Business Profile Pin at Parthiv Prime, Opp. Kasindra Gate', 'You', 'Pending'],
      ['Phase 1', 'WhatsApp Business Greeting, Away Message & 5 Quick Replies (+91 85117 41151)', 'You', 'Pending'],
      ['Phase 1', 'Teacher CV Screening & Hire ECCEd/NTT Lead Teacher', 'You + Antigravity', 'In Progress'],
      ['Phase 1', 'Place 2×5 ft Gate Standee & Distribute Kasindra Newspaper/Clinic Flyers', 'You', 'Pending'],
      ['Phase 1', '15 Dec WhatsApp Status Launch Wave (15–20 Contacts Reshare)', 'You', 'Pending'],
      ['Phase 2', 'Phone-Shot Reels (NEP Age Confusion EN+GUJ, Founder Intro, Day Care)', 'You + Antigravity', 'Pending'],
      ['Phase 2', 'Hyper-Local Meta Ads (4–5 km Pin Around Kasindra Gate)', 'You + Antigravity', 'Pending'],
      ['Phase 2', 'Sunday Free Play & Art Morning / Pre-Uttarayan Kids Camp', 'You', 'Pending'],
      ['Phase 3', 'H&G School App (PWA) & Teacher Dry Run Before March 2027', 'Antigravity + You', 'Pending']
    ];
    check.getRange(1, 1, rows.length, 4).setValues(rows);
    check.getRange(1, 1, 1, 4).setBackground('#0D2B6B').setFontColor('#FFFFFF').setFontWeight('bold');
    check.setFrozenRows(1);
    check.setColumnWidth(1, 100);
    check.setColumnWidth(2, 420);
    check.setColumnWidth(3, 160);
    check.setColumnWidth(4, 120);
  }
  return check;
}

function cleanPhone_(p) {
  const d = String(p || '').replace(/\D/g, '');
  return d.length >= 10 ? d.slice(-10) : d;
}

function jsonOut_(obj) {
  return ContentService
    .createTextOutput(JSON.stringify(obj))
    .setMimeType(ContentService.MimeType.JSON);
}
