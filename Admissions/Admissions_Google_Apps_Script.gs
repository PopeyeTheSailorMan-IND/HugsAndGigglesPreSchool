/**
 * Hugs and Giggles® — Staff Inquiry Desk & Admissions Google Apps Script
 * ----------------------------------------------------------------------
 * School: Hugs and Giggles® Pre-Primary School & Day Care Facility
 * Address: Hall 2, 2nd Floor, Parthvi Prime, Opp. Kasindra Gate, Kasindra, Ahmedabad – 382210
 * Phone / WhatsApp: +91 85117 41151 | Email: hugsandgigglesahmd@gmail.com
 *
 * SETUP (5 Minutes under hugsandgigglesahmd@gmail.com):
 * 1. Create Google Sheet "H&G Admissions 2027-28" under hugsandgigglesahmd@gmail.com
 * 2. Extensions → Apps Script → paste this code → Save.
 * 3. Project Settings (gear) → Script Properties → Add:
 *      STAFF_PIN = your chosen 4-6 digit PIN (default if omitted: 2027)
 *      (Optional) GEMINI_API_KEY = your free Google AI Studio key
 * 4. Select "setupSheets" and click Run once (approve permissions).
 * 5. Deploy → New deployment → Web app → Execute as: Me | Who has access: Anyone.
 */

const ADM_CONFIG = {
  DATA_SHEET: 'Admissions_Data',
  SUMMARY_SHEET: 'Summary_Dashboard',
  CHECKLIST_SHEET: 'Launch_Checklist',
  SCHOOL_EMAIL: 'hugsandgigglesahmd@gmail.com',
  SEND_EMAIL_ALERTS: true,
  DEFAULT_STAFF_PIN: '2027',
  GEMINI_MODELS: ['gemini-3.8-flash', 'gemini-4-hydrogen', 'gemini-2.5-flash']
};

const ADM_HEADERS = [
  'Inquiry No.',                      // 1  (A)
  'Inquiry Date',                     // 2  (B)
  'Submitted At',                     // 3  (C)
  'Child Name',                       // 4  (D)
  'Child DOB',                        // 5  (E)
  'Gender',                           // 6  (F)
  'NEP Eligible Program',             // 7  (G)
  'Program Opted',                    // 8  (H)
  'Previous School',                  // 9  (I)
  'Father Name',                      // 10 (J)
  'Mother Name',                      // 11 (K)
  'Primary / WA No.',                 // 12 (L)
  '1-Tap WhatsApp Link',              // 13 (M)
  'Alternate No.',                    // 14 (N)
  'Residential Address',              // 15 (O)
  'Lead Source',                      // 16 (P)
  'Preferred Visit Date/Time',        // 17 (Q)
  'Early-Bird ₹2,000 OFF Discussed?', // 18 (R)
  'Fee Quote Given',                  // 19 (S)
  'Transport / Day Care & Notes',     // 20 (T)
  'Lead Status / Outcome',            // 21 (U)
  'Next Follow-Up Date',              // 22 (V)
  'FU1 Date',                         // 23 (W)
  'FU1 By',                           // 24 (X)
  'FU1 Mode',                         // 25 (Y)
  'FU1 Remarks',                      // 26 (Z)
  'FU2 Date',                         // 27 (AA)
  'FU2 By',                           // 28 (AB)
  'FU2 Mode',                         // 29 (AC)
  'FU2 Remarks',                      // 30 (AD)
  'FU3 Date',                         // 31 (AE)
  'FU3 By',                           // 32 (AF)
  'FU3 Mode',                         // 33 (AG)
  'FU3 Remarks',                      // 34 (AH)
  'Final Outcome Remarks',            // 35 (AI)
  'Updated At',                       // 36 (AJ)
  'Sync Key'                          // 37 (AK)
];

function setupSheets() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  ensureAdmissionsSheet_(ss);
  ensureSummarySheet_(ss);
  ensureChecklistSheet_(ss);
  SpreadsheetApp.flush();
  return {
    ok: true,
    message: 'All 3 tabs (Admissions_Data, Summary_Dashboard, Launch_Checklist) initialized!'
  };
}

function doGet(e) {
  try {
    const action = (e && e.parameter && e.parameter.action) ? e.parameter.action : 'health';
    if (action === 'list') {
      assertPin_((e && e.parameter) ? e.parameter.pin : '');
      return jsonOut_({ ok: true, leads: listLeads_() });
    }
    return jsonOut_({
      ok: true,
      app: 'Hugs and Giggles® Staff Inquiry Desk & Admissions',
      academicYear: '2027-28',
      school: 'Hugs and Giggles® Pre-Primary School & Day Care',
      pinRequired: true
    });
  } catch (err) {
    return jsonOut_({ ok: false, error: err.message || String(err) });
  }
}

function doPost(e) {
  try {
    const raw = (e && e.postData && e.postData.contents) ? e.postData.contents : '{}';
    const body = JSON.parse(raw);
    const action = body.action || 'save_inquiry';

    if (action === 'ask_ai') {
      return jsonOut_(handleAskAI_(body));
    }

    if (action === 'submit_inquiry') {
      // Backwards-compatible public submission endpoint for H&G_Admission_Assistant.html
      return jsonOut_(saveInquiryRecord_(body, false));
    }

    // Staff-protected endpoints
    assertPin_(body.pin);

    if (action === 'verify_pin' || action === 'list') {
      return jsonOut_({
        ok: true,
        leads: listLeads_(),
        serverTime: Utilities.formatDate(new Date(), Session.getScriptTimeZone() || 'Asia/Kolkata', 'dd MMM yyyy, hh:mm a')
      });
    }
    if (action === 'save_inquiry') {
      return jsonOut_(saveInquiryRecord_(body.record || body, true));
    }
    if (action === 'update_followup') {
      return jsonOut_(saveInquiryRecord_(body.record || body, false));
    }
    if (action === 'sync_batch') {
      const records = Array.isArray(body.records) ? body.records : [];
      const synced = [];
      for (let i = 0; i < records.length; i++) {
        synced.push(saveInquiryRecord_(records[i], false));
      }
      return jsonOut_({ ok: true, syncedCount: synced.length, leads: listLeads_() });
    }
    if (action === 'setup') {
      return jsonOut_(setupSheets());
    }

    return jsonOut_({ ok: false, error: 'Unknown action: ' + action });
  } catch (err) {
    return jsonOut_({ ok: false, error: err.message || String(err) });
  }
}

function getConfiguredPin_() {
  const propPin = PropertiesService.getScriptProperties().getProperty('STAFF_PIN');
  return String(propPin || ADM_CONFIG.DEFAULT_STAFF_PIN).trim();
}

function assertPin_(providedPin) {
  const expected = getConfiguredPin_();
  const actual = String(providedPin || '').trim();
  if (!actual || actual !== expected) {
    throw new Error('INVALID_PIN: Incorrect Staff PIN. Please check your Staff PIN in Script Properties (default: 2027).');
  }
}

function saveInquiryRecord_(rec, sendAlert) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ensureAdmissionsSheet_(ss);
  ensureSummarySheet_(ss);
  ensureChecklistSheet_(ss);

  const tz = Session.getScriptTimeZone() || 'Asia/Kolkata';
  const now = new Date();
  const nowStr = Utilities.formatDate(now, tz, 'dd MMM yyyy, hh:mm a');
  const todayStr = Utilities.formatDate(now, tz, 'yyyy-MM-dd');

  const syncKey = String(rec.syncKey || rec.clientSyncId || '').trim();
  const existingRowIdx = findRowBySyncOrInquiry_(sheet, syncKey, rec.inquiryNo);

  let inquiryNo = String(rec.inquiryNo || '').trim();
  if (!inquiryNo) {
    const nextNum = Math.max(1, sheet.getLastRow());
    inquiryNo = 'HG-INQ-' + String(nextNum).padStart(3, '0');
  }

  const phoneClean = cleanPhone_(rec.primaryPhone || rec.mobile || rec.phone || '');
  const altClean = cleanPhone_(rec.alternatePhone || '');
  const waLink = phoneClean.length === 10 ? ('https://wa.me/91' + phoneClean) : '';

  const programText = Array.isArray(rec.programs)
    ? rec.programs.join(' + ')
    : String(rec.programOpted || rec.programApplying || rec.eligibleProgram || 'Not Specified');

  const status = String(rec.status || rec.leadStatus || 'New Inquiry').trim() || 'New Inquiry';
  const fu1 = rec.fu1 || {};
  const fu2 = rec.fu2 || {};
  const fu3 = rec.fu3 || {};

  let submittedAt = String(rec.submittedAt || '').trim();
  if (!submittedAt) submittedAt = nowStr;

  const finalSyncKey = syncKey || ('SYNC-' + inquiryNo + '-' + now.getTime());

  const rowValues = [
    inquiryNo,
    rec.inquiryDate || todayStr,
    submittedAt,
    rec.childName || '',
    rec.childDob || '',
    rec.gender || '',
    rec.eligibleProgram || '',
    programText,
    rec.previousSchool || '',
    rec.fatherName || '',
    rec.motherName || '',
    phoneClean || String(rec.primaryPhone || rec.mobile || ''),
    waLink,
    altClean || String(rec.alternatePhone || ''),
    rec.address || rec.area || '',
    rec.leadSource || 'Walk-in',
    rec.preferredVisit || rec.visitSlot || '',
    rec.earlyBirdDiscussed || 'Not Yet',
    rec.feeQuote || '',
    rec.notes || '',
    status,
    rec.nextFollowUpDate || '',
    fu1.date || '',
    fu1.by || '',
    fu1.mode || '',
    fu1.remarks || '',
    fu2.date || '',
    fu2.by || '',
    fu2.mode || '',
    fu2.remarks || '',
    fu3.date || '',
    fu3.by || '',
    fu3.mode || '',
    fu3.remarks || '',
    rec.outcomeRemarks || '',
    nowStr,
    finalSyncKey
  ];

  let targetRow;
  if (existingRowIdx > 1) {
    targetRow = existingRowIdx;
    // Preserve original Submitted At if updating an existing row
    const origSubmitted = sheet.getRange(targetRow, 3).getValue();
    if (origSubmitted) rowValues[2] = String(origSubmitted);
    sheet.getRange(targetRow, 1, 1, ADM_HEADERS.length).setValues([rowValues]);
  } else {
    sheet.appendRow(rowValues);
    targetRow = sheet.getLastRow();
  }

  styleStatusCell_(sheet.getRange(targetRow, 21), status);

  if (sendAlert && existingRowIdx <= 1 && ADM_CONFIG.SEND_EMAIL_ALERTS) {
    sendLeadAlertEmail_({
      inquiryNo: inquiryNo,
      childName: rowValues[3],
      childDob: rowValues[4],
      gender: rowValues[5],
      eligibleProgram: rowValues[6],
      programOpted: rowValues[7],
      fatherName: rowValues[9],
      motherName: rowValues[10],
      phone: rowValues[11],
      waLink: waLink,
      address: rowValues[14],
      leadSource: rowValues[15],
      preferredVisit: rowValues[16],
      earlyBirdDiscussed: rowValues[17],
      feeQuote: rowValues[18],
      notes: rowValues[19]
    });
  }

  return {
    ok: true,
    inquiryNo: inquiryNo,
    syncKey: finalSyncKey,
    updatedAt: nowStr,
    whatsappLink: waLink
  };
}

function findRowBySyncOrInquiry_(sheet, syncKey, inquiryNo) {
  const lastRow = sheet.getLastRow();
  if (lastRow <= 1) return -1;
  const numRows = lastRow - 1;
  const syncVals = sheet.getRange(2, 37, numRows, 1).getValues();
  const inqVals = sheet.getRange(2, 1, numRows, 1).getValues();

  if (syncKey) {
    for (let i = 0; i < numRows; i++) {
      if (String(syncVals[i][0]).trim() === syncKey) return i + 2;
    }
  }
  if (inquiryNo) {
    const cleanInq = String(inquiryNo).trim();
    for (let i = 0; i < numRows; i++) {
      if (String(inqVals[i][0]).trim() === cleanInq) return i + 2;
    }
  }
  return -1;
}

function styleStatusCell_(cell, status) {
  const map = {
    'New Inquiry': ['#FEF9C3', '#854D0E'],
    'Follow-Up Needed': ['#FFEDD5', '#9A3412'],
    'Campus Visit Scheduled': ['#E0F2FE', '#075985'],
    'Visited Campus': ['#EDE9FE', '#5B21B6'],
    'Admission Confirmed': ['#DCFCE7', '#166534'],
    'Not Interested': ['#F1F5F9', '#475569']
  };
  const colors = map[status] || ['#FEF9C3', '#854D0E'];
  cell.setBackground(colors[0]).setFontColor(colors[1]).setFontWeight('bold');
}

function listLeads_() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ensureAdmissionsSheet_(ss);
  if (sheet.getLastRow() <= 1) return [];
  const rows = sheet.getRange(2, 1, sheet.getLastRow() - 1, ADM_HEADERS.length).getValues();
  return rows.map(r => ({
    inquiryNo: String(r[0] || ''),
    inquiryDate: formatSheetDate_(r[1]),
    submittedAt: String(r[2] || ''),
    childName: String(r[3] || ''),
    childDob: formatSheetDate_(r[4]),
    gender: String(r[5] || ''),
    eligibleProgram: String(r[6] || ''),
    programOpted: String(r[7] || ''),
    previousSchool: String(r[8] || ''),
    fatherName: String(r[9] || ''),
    motherName: String(r[10] || ''),
    primaryPhone: String(r[11] || ''),
    waLink: String(r[12] || ''),
    alternatePhone: String(r[13] || ''),
    address: String(r[14] || ''),
    leadSource: String(r[15] || ''),
    preferredVisit: String(r[16] || ''),
    earlyBirdDiscussed: String(r[17] || ''),
    feeQuote: String(r[18] || ''),
    notes: String(r[19] || ''),
    status: String(r[20] || 'New Inquiry'),
    nextFollowUpDate: formatSheetDate_(r[21]),
    fu1: { date: formatSheetDate_(r[22]), by: String(r[23] || ''), mode: String(r[24] || ''), remarks: String(r[25] || '') },
    fu2: { date: formatSheetDate_(r[26]), by: String(r[27] || ''), mode: String(r[28] || ''), remarks: String(r[29] || '') },
    fu3: { date: formatSheetDate_(r[30]), by: String(r[31] || ''), mode: String(r[32] || ''), remarks: String(r[33] || '') },
    outcomeRemarks: String(r[34] || ''),
    updatedAt: String(r[35] || ''),
    syncKey: String(r[36] || '')
  })).reverse();
}

function formatSheetDate_(val) {
  if (!val) return '';
  if (Object.prototype.toString.call(val) === '[object Date]' && !isNaN(val.getTime())) {
    const tz = Session.getScriptTimeZone() || 'Asia/Kolkata';
    return Utilities.formatDate(val, tz, 'yyyy-MM-dd');
  }
  return String(val);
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
    '- Motto: Play • Learn • Explore • Grow',
    '- Campus Address: Hall 2, 2nd Floor, Parthvi Prime, Opp. Kasindra Gate, Kasindra, Ahmedabad – 382210',
    '- Phone / WhatsApp: +91 85117 41151 | Official Email: hugsandgigglesahmd@gmail.com',
    '- School Timings: 8:30 AM – 12:30 PM | Day Care Timings: 8:30 AM – 6:30 PM',
    '- NEP 2020 / Gujarat Cut-off (AY 2027–28): 1st June, 2027:',
    '  * Playgroup (2–3 yrs): Born 02 Jun 2024 – 01 Jun 2025 | Annual Fee: ₹25,000',
    '  * Nursery (3–4 yrs): Born 02 Jun 2023 – 01 Jun 2024 | Annual Fee: ₹27,000',
    '  * Junior KG (4–5 yrs): Born 02 Jun 2022 – 01 Jun 2023 | Annual Fee: ₹28,000',
    '  * Senior KG (5–6 yrs): Born 02 Jun 2021 – 01 Jun 2022 | Annual Fee: ₹30,000',
    '  * Day Care: Minimum age 2+ years (fee separate).',
    '- Early-Bird Offer: FLAT ₹2,000/- OFF per admission on Pre-Primary programs ONLY, valid till 28th Feb 2027.',
    '- Preferred response language: ' + lang
  ].join('\n');

  const payload = {
    contents: [{ parts: [{ text: systemFacts + '\n\nParent Question: ' + question }] }],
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
    const subject = 'New Inquiry (' + lead.inquiryNo + '): ' + lead.childName + ' — ' + lead.programOpted;
    const body = [
      'New Parent Inquiry logged in Hugs and Giggles® Staff Inquiry Desk:',
      '',
      'Inquiry No.: ' + lead.inquiryNo,
      'Child Name: ' + lead.childName + ' (' + (lead.gender || '-') + ')',
      'Child DOB: ' + lead.childDob + ' | NEP Eligible: ' + lead.eligibleProgram,
      'Program Opted: ' + lead.programOpted,
      'Father Name: ' + lead.fatherName + ' | Mother Name: ' + lead.motherName,
      'Primary / WA: ' + lead.phone + ' (' + lead.waLink + ')',
      'Address: ' + lead.address,
      'Lead Source: ' + lead.leadSource,
      'Preferred Visit: ' + lead.preferredVisit,
      'Early-Bird ₹2,000 OFF Discussed: ' + lead.earlyBirdDiscussed,
      'Fee Quote Given: ' + lead.feeQuote,
      'Notes: ' + lead.notes
    ].join('\n');
    MailApp.sendEmail(ADM_CONFIG.SCHOOL_EMAIL, subject, body);
  } catch (e) {
    // Ignore email quota errors so lead still saves cleanly
  }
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
    sheet.setColumnWidths(1, ADM_HEADERS.length, 135);
    sheet.setColumnWidth(15, 220);
    sheet.setColumnWidth(20, 220);
    sheet.setColumnWidth(26, 200);
    sheet.setColumnWidth(30, 200);
    sheet.setColumnWidth(34, 200);
    sheet.setColumnWidth(35, 220);
  }
  return sheet;
}

function ensureSummarySheet_(ss) {
  let summary = ss.getSheetByName(ADM_CONFIG.SUMMARY_SHEET);
  if (!summary) summary = ss.insertSheet(ADM_CONFIG.SUMMARY_SHEET);
  if (summary.getLastRow() === 0) {
    const d = ADM_CONFIG.DATA_SHEET;
    const rows = [
      ['Hugs and Giggles® — Admissions 2027–28 Summary', ''],
      ['Total Parent Enquiries', `=COUNTA(${d}!A2:A)`],
      ['Early-Bird ₹2,000 OFF Discussed', `=COUNTIF(${d}!R2:R, "Yes*")`],
      ['Day Care Interest (Opted)', `=COUNTIF(${d}!H2:H, "*Day Care*")`],
      ['', ''],
      ['By Program Opted', 'Count'],
      ['Playgroup (2–3 yrs)', `=COUNTIF(${d}!H2:H, "*Playgroup*")`],
      ['Nursery (3–4 yrs)', `=COUNTIF(${d}!H2:H, "*Nursery*")`],
      ['Junior KG (4–5 yrs)', `=COUNTIF(${d}!H2:H, "*Jr. KG*") + COUNTIF(${d}!H2:H, "*Junior KG*")`],
      ['Senior KG (5–6 yrs)', `=COUNTIF(${d}!H2:H, "*Sr. KG*") + COUNTIF(${d}!H2:H, "*Senior KG*")`],
      ['Day Care (2+ yrs)', `=COUNTIF(${d}!H2:H, "*Day Care*")`],
      ['', ''],
      ['By Lead Status / Outcome', 'Count'],
      ['New Inquiry', `=COUNTIF(${d}!U2:U, "New Inquiry")`],
      ['Follow-Up Needed', `=COUNTIF(${d}!U2:U, "Follow-Up Needed")`],
      ['Campus Visit Scheduled', `=COUNTIF(${d}!U2:U, "Campus Visit Scheduled")`],
      ['Visited Campus', `=COUNTIF(${d}!U2:U, "Visited Campus")`],
      ['Admission Confirmed', `=COUNTIF(${d}!U2:U, "Admission Confirmed")`],
      ['Not Interested', `=COUNTIF(${d}!U2:U, "Not Interested")`]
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
      ['Phase 1', 'Deploy Google Sheet + Staff Inquiry Desk (PIN Protected)', 'You + Antigravity', 'In Progress'],
      ['Phase 1', 'Host Staff Inquiry Desk on GitHub Pages for Anywhere Access', 'You + Antigravity', 'Pending'],
      ['Phase 1', 'Regenerate Launch Posters & Gate Standee with Hall 2, 2nd Floor', 'Antigravity', 'Pending'],
      ['Phase 1', 'Google Business Profile Pin at Parthvi Prime, Opp. Kasindra Gate', 'You', 'Pending'],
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
