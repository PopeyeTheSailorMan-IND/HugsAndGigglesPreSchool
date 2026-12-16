/**
 * Hugs and Giggles® — Teacher CV AI Auto-Extractor & Hiring Hub (Google Apps Script)
 * ---------------------------------------------------------------------------------
 * School: Hugs and Giggles® Pre-Primary School & Day Care Facility
 * Address: Hall 2, 2nd Floor, Parthvi Prime, Opp. Kasindra Gate, Kasindra, Ahmedabad – 382210
 * Email: hugsandgigglesahmd@gmail.com | WhatsApp: +91 85117 41151
 *
 * SETUP (5 Minutes, Zero Coding):
 * 1. Create a Google Sheet named "H&G Teacher Hiring 2027-28" under hugsandgigglesahmd@gmail.com
 * 2. Open Extensions → Apps Script, delete default code, and paste this entire file.
 * 3. In Apps Script left sidebar: Project Settings (gear icon) → Script Properties → Add:
 *      Property: GEMINI_API_KEY
 *      Value:    <your free API key from https://aistudio.google.com/apikey>
 * 4. Click "setupSheets" in the top toolbar and click Run once (approve permissions).
 * 5. Click Deploy → New deployment → Type: Web app
 *      Execute as: Me | Who has access: Anyone
 * 6. Copy the Web App URL and paste it inside Teacher_CV_Uploader.html!
 */

const CONFIG = {
  SHEET_NAME: 'Teacher_CVs',
  SUMMARY_SHEET_NAME: 'Summary_Dashboard',
  DRIVE_FOLDER_NAME: 'H&G_Teacher_Resumes',
  SCHOOL_EMAIL: 'hugsandgigglesahmd@gmail.com',
  SEND_EMAIL_ON_NEW_CV: false, // Set true if you want an email alert for every uploaded CV
  GEMINI_MODELS: ['gemini-3.8-flash', 'gemini-4-hydrogen', 'gemini-2.5-flash']
};

const HEADERS = [
  'Candidate ID',
  'Submitted Date',
  'Candidate Name',
  'Phone / WhatsApp',
  'WhatsApp Link',
  'Email',
  'Residential Area',
  'Distance Band',
  'Best Fit Role',
  'Program Level Fit',
  'Highest Qualification',
  'Preschool Training',
  'Experience Years',
  'Previous Schools / Summary',
  'Languages',
  'English Fluency',
  'Shift Fit',
  'Expected Salary',
  'Match Tier',
  'Hiring Stage',
  'Interview Score (1-5)',
  'Knows Local Parents?',
  'Notes',
  'Original CV Link',
  'Source File Name',
  'Duplicate Check'
];

/**
 * Run this once manually from the Apps Script editor to initialize formatted tabs.
 */
function setupSheets() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ensureMainSheet_(ss);
  ensureSummarySheet_(ss);
  ensureDriveFolder_();
  SpreadsheetApp.flush();
  return { ok: true, message: 'Sheets & Drive folder initialized!', sheetName: sheet.getName() };
}

function doGet(e) {
  try {
    const action = (e && e.parameter && e.parameter.action) ? e.parameter.action : 'health';
    if (action === 'list') {
      return jsonResponse_({ ok: true, candidates: listCandidates_() });
    }
    return jsonResponse_({
      ok: true,
      app: 'Hugs and Giggles® Teacher CV AI Extractor',
      version: '1.0',
      sheet: CONFIG.SHEET_NAME
    });
  } catch (err) {
    return jsonResponse_({ ok: false, error: err.message });
  }
}

function doPost(e) {
  try {
    const raw = (e && e.postData && e.postData.contents) ? e.postData.contents : '{}';
    const body = JSON.parse(raw);
    const action = body.action || 'upload_and_extract';

    if (action === 'upload_and_extract') {
      return jsonResponse_(handleUploadAndExtract_(body));
    }
    if (action === 'update_candidate') {
      return jsonResponse_(handleUpdateCandidate_(body));
    }
    if (action === 'import_batch') {
      return jsonResponse_(handleImportBatch_(body));
    }
    if (action === 'setup') {
      return jsonResponse_(setupSheets());
    }
    return jsonResponse_({ ok: false, error: 'Unknown action: ' + action });
  } catch (err) {
    return jsonResponse_({ ok: false, error: err.message || String(err) });
  }
}

function handleUploadAndExtract_(body) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ensureMainSheet_(ss);
  ensureSummarySheet_(ss);

  const files = Array.isArray(body.files) && body.files.length
    ? body.files
    : (body.base64Data ? [{ fileName: body.fileName || 'Resume', mimeType: body.mimeType || 'application/pdf', base64Data: body.base64Data }] : []);

  if (!files.length) {
    throw new Error('No PDF or image file received.');
  }

  // 1. Save uploaded file(s) to Google Drive
  const folder = ensureDriveFolder_();
  const savedLinks = [];
  const fileNames = [];

  files.forEach((f, idx) => {
    const safeName = sanitizeFileName_(f.fileName || ('Resume_' + (idx + 1)));
    const bytes = Utilities.base64Decode(f.base64Data);
    const blob = Utilities.newBlob(bytes, f.mimeType || 'application/octet-stream', safeName);
    const driveFile = folder.createFile(blob);
    try {
      driveFile.setSharing(DriveApp.Access.ANYONE_WITH_LINK, DriveApp.Permission.VIEW);
    } catch (shareErr) {
      // Fallback silently if domain policy restricts public link sharing
    }
    savedLinks.push(driveFile.getUrl());
    fileNames.push(safeName);
  });

  // 2. Call Gemini AI to extract structured candidate info from PDF/Images
  const extracted = extractWithGemini_(files, body.manualNotes || '');

  // 3. Build standardized candidate row & check duplicates
  const candidate = normalizeCandidate_(extracted, {
    driveUrl: savedLinks.join(' | '),
    fileName: fileNames.join(', '),
    manualNotes: body.manualNotes || '',
    sheet: sheet
  });

  // 4. Save row to Google Sheet
  const rowValues = candidateToRow_(candidate);
  sheet.appendRow(rowValues);
  const rowNumber = sheet.getLastRow();

  // Style Match Tier cell
  styleRow_(sheet, rowNumber, candidate.matchTier);

  // Optional email alert
  if (CONFIG.SEND_EMAIL_ON_NEW_CV) {
    sendEmailAlert_(candidate);
  }

  return {
    ok: true,
    rowNumber: rowNumber,
    candidate: candidate
  };
}

function handleUpdateCandidate_(body) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ensureMainSheet_(ss);
  const id = String(body.candidateId || '').trim();
  if (!id) throw new Error('candidateId is required');

  const data = sheet.getDataRange().getValues();
  let targetRow = -1;
  for (let r = 1; r < data.length; r++) {
    if (String(data[r][0]).trim() === id) {
      targetRow = r + 1;
      break;
    }
  }
  if (targetRow === -1) throw new Error('Candidate not found: ' + id);

  const updates = body.updates || {};
  const fieldMap = {
    name: 3,
    phone: 4,
    email: 6,
    area: 7,
    distanceBand: 8,
    bestFitRole: 9,
    programFit: 10,
    qualification: 11,
    preschoolTraining: 12,
    experienceYears: 13,
    previousSchools: 14,
    languages: 15,
    englishFluency: 16,
    shiftFit: 17,
    expectedSalary: 18,
    matchTier: 19,
    hiringStage: 20,
    interviewScore: 21,
    knowsLocalParents: 22,
    notes: 23
  };

  Object.keys(updates).forEach(key => {
    if (fieldMap[key]) {
      sheet.getRange(targetRow, fieldMap[key]).setValue(updates[key]);
    }
  });

  if (updates.phone !== undefined) {
    sheet.getRange(targetRow, 5).setValue(buildWhatsAppLink_(updates.phone));
  }
  if (updates.matchTier !== undefined) {
    styleRow_(sheet, targetRow, updates.matchTier);
  }

  return { ok: true, candidateId: id, rowNumber: targetRow };
}

function handleImportBatch_(body) {
  const items = Array.isArray(body.candidates) ? body.candidates : [];
  if (!items.length) throw new Error('No candidates provided in batch');

  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ensureMainSheet_(ss);
  ensureSummarySheet_(ss);

  const imported = [];
  items.forEach(item => {
    const candidate = normalizeCandidate_(item, {
      driveUrl: item.cvLink || '',
      fileName: item.sourceFile || '',
      manualNotes: item.notes || '',
      sheet: sheet
    });
    sheet.appendRow(candidateToRow_(candidate));
    const rowNumber = sheet.getLastRow();
    styleRow_(sheet, rowNumber, candidate.matchTier);
    imported.push(candidate);
  });

  return { ok: true, count: imported.length, candidates: imported };
}

function extractWithGemini_(files, manualNotes) {
  const apiKey = PropertiesService.getScriptProperties().getProperty('GEMINI_API_KEY');
  if (!apiKey) {
    throw new Error('GEMINI_API_KEY is missing in Script Properties. See SETUP_GUIDE_NON_CODER.md.');
  }

  const prompt = [
    'You are an HR assistant for "Hugs and Giggles® Pre-Primary School & Day Care Facility", located at Hall 2, 2nd Floor, Parthvi Prime, Opp. Kasindra Gate, Kasindra, Ahmedabad – 382210, Gujarat, India.',
    'Programs: Playgroup (2–3 yrs), Nursery (3–4 yrs), Jr. KG (4–5 yrs), Sr. KG (5–6 yrs), Day Care (2+ yrs, 8:30 AM–6:30 PM). School hours: 8:30 AM–12:30 PM.',
    '',
    'Carefully read the attached teacher/staff resume (PDF or photo/screenshot) and extract all available details into STRICT JSON with these exact keys:',
    '{',
    '  "name": "Full name of candidate (or Unknown)",',
    '  "phone": "Primary 10-digit mobile number if found, else empty string",',
    '  "email": "Email address if found, else empty string",',
    '  "area": "Residential area/locality/city (e.g., Kasindra, Sarkhej, Changodar, Vejalpur, Dholka Road, Paldi, Ahmedabad)",',
    '  "distanceBand": "One of: < 5 km (Kasindra / Local) | 5–10 km | 10+ km | Unknown",',
    '  "bestFitRole": "One of: Lead Pre-Primary Teacher | Assistant Teacher | Day Care Caregiver | Activity / Art Teacher | Admin / Coordinator",',
    '  "programFit": "Best suited among: Playgroup | Nursery | Jr. KG / Sr. KG | Day Care (2+ yrs) | All Pre-Primary",',
    '  "qualification": "Highest academic degree (e.g., B.A., B.Com., M.A., 12th Pass)",',
    '  "preschoolTraining": "One of: ECCEd | Montessori | NTT | B.Ed | PTC | None / Other",',
    '  "experienceYears": "One of: Fresher (0 yrs) | 1–2 yrs | 3–5 yrs | 5+ yrs",',
    '  "previousSchools": "Short summary of teaching/work experience & previous schools/organizations",',
    '  "languages": "Comma-separated known languages (e.g., English, Gujarati, Hindi)",',
    '  "englishFluency": "Estimate from resume writing/qualifications: Fluent | Moderate | Basic",',
    '  "shiftFit": "One of: Morning (8:30–12:30) | Full-Day Day Care (8:30–6:30) | Flexible",',
    '  "expectedSalary": "Mentioned salary expectation if any, else Not Mentioned",',
    '  "notes": "2-line helpful HR summary mentioning strengths, certifications, or gaps"',
    '}',
    '',
    'Distance guide from Kasindra Gate (382210):',
    '- < 5 km (Kasindra / Local): Kasindra, Bakrol, Visalpur, Dholka Road nearby, Miroli, Tajpur, Changodar nearby.',
    '- 5–10 km: Sarkhej, Makarba, Sanand, Juhapura, Bopal, South Bopal, Vejalpur, Lambha, Aslali.',
    '- 10+ km: East Ahmedabad (Nikol, Naroda, Vastral, Bapunagar), Chandkheda, Sabarmati, Gota, Gandhinagar, distant cities.',
    manualNotes ? ('Extra note from school founder: ' + manualNotes) : ''
  ].join('\n');

  const parts = [{ text: prompt }];
  files.forEach(f => {
    parts.push({
      inline_data: {
        mime_type: f.mimeType || 'image/jpeg',
        data: f.base64Data
      }
    });
  });

  const payload = {
    contents: [{ parts: parts }],
    generationConfig: {
      temperature: 0.1,
      responseMimeType: 'application/json'
    }
  };

  let lastError = 'Unknown Gemini API error';
  for (let i = 0; i < CONFIG.GEMINI_MODELS.length; i++) {
    const model = CONFIG.GEMINI_MODELS[i];
    const url = 'https://generativelanguage.googleapis.com/v1beta/models/' + model + ':generateContent';
    const resp = UrlFetchApp.fetch(url, {
      method: 'post',
      contentType: 'application/json',
      headers: { 'x-goog-api-key': apiKey },
      payload: JSON.stringify(payload),
      muteHttpExceptions: true
    });

    const code = resp.getResponseCode();
    const text = resp.getContentText();
    if (code >= 200 && code < 300) {
      const parsed = JSON.parse(text);
      const rawJsonText = parsed.candidates && parsed.candidates[0] && parsed.candidates[0].content && parsed.candidates[0].content.parts
        ? parsed.candidates[0].content.parts.map(p => p.text || '').join('')
        : '{}';
      const cleaned = rawJsonText.replace(/^```json\s*/i, '').replace(/```$/i, '').trim();
      return JSON.parse(cleaned);
    }
    lastError = 'Model ' + model + ' (' + code + '): ' + text.slice(0, 220);
    if (code === 401 || code === 403) break; // Invalid key, don't retry models
  }
  throw new Error('Gemini extraction failed: ' + lastError);
}

function normalizeCandidate_(raw, meta) {
  const sheet = meta.sheet;
  const existing = sheet.getLastRow() > 1 ? sheet.getRange(2, 1, sheet.getLastRow() - 1, HEADERS.length).getValues() : [];

  const nextNum = existing.length + 1;
  const id = raw.candidateId || ('HG-CV-' + String(nextNum).padStart(3, '0'));
  const phoneClean = cleanPhone_(raw.phone || '');
  const emailClean = String(raw.email || '').trim().toLowerCase();

  // Duplicate check by last 10 phone digits or email
  let isDuplicate = false;
  existing.forEach(r => {
    const rPhone = cleanPhone_(String(r[3] || ''));
    const rEmail = String(r[5] || '').trim().toLowerCase();
    if ((phoneClean && rPhone && phoneClean.slice(-10) === rPhone.slice(-10)) ||
        (emailClean && rEmail && emailClean === rEmail)) {
      isDuplicate = true;
    }
  });

  const distanceBand = raw.distanceBand || 'Unknown';
  const preschoolTraining = raw.preschoolTraining || 'None / Other';
  const experienceYears = raw.experienceYears || 'Fresher (0 yrs)';
  const englishFluency = raw.englishFluency || 'Moderate';

  const matchTier = raw.matchTier || computeMatchTier_({
    distanceBand: distanceBand,
    preschoolTraining: preschoolTraining,
    experienceYears: experienceYears,
    englishFluency: englishFluency
  });

  const combinedNotes = [raw.notes || '', meta.manualNotes || ''].filter(Boolean).join(' | ');

  return {
    candidateId: id,
    submittedDate: raw.submittedDate || Utilities.formatDate(new Date(), Session.getScriptTimeZone() || 'Asia/Kolkata', 'dd MMM yyyy'),
    name: raw.name || 'Unknown Candidate',
    phone: phoneClean || (raw.phone || ''),
    whatsappLink: buildWhatsAppLink_(phoneClean || raw.phone || ''),
    email: raw.email || '',
    area: raw.area || 'Not Mentioned',
    distanceBand: distanceBand,
    bestFitRole: raw.bestFitRole || 'Assistant Teacher',
    programFit: raw.programFit || 'All Pre-Primary',
    qualification: raw.qualification || 'Not Mentioned',
    preschoolTraining: preschoolTraining,
    experienceYears: experienceYears,
    previousSchools: raw.previousSchools || '',
    languages: raw.languages || 'Gujarati, Hindi',
    englishFluency: englishFluency,
    shiftFit: raw.shiftFit || 'Morning (8:30–12:30)',
    expectedSalary: raw.expectedSalary || 'Not Mentioned',
    matchTier: matchTier,
    hiringStage: raw.hiringStage || 'New CV',
    interviewScore: raw.interviewScore || '',
    knowsLocalParents: raw.knowsLocalParents || 'To Ask',
    notes: combinedNotes,
    cvLink: meta.driveUrl || raw.cvLink || '',
    sourceFile: meta.fileName || raw.sourceFile || '',
    duplicateCheck: isDuplicate ? 'Possible Duplicate' : 'Unique'
  };
}

function computeMatchTier_(c) {
  let score = 0;
  if (c.distanceBand.indexOf('< 5 km') === 0) score += 3;
  else if (c.distanceBand.indexOf('5–10 km') === 0) score += 2;
  else if (c.distanceBand.indexOf('10+ km') === 0) score -= 1;

  if (['ECCEd', 'Montessori', 'NTT', 'B.Ed', 'PTC'].indexOf(c.preschoolTraining) !== -1) score += 3;
  if (c.experienceYears !== 'Fresher (0 yrs)') score += 2;
  if (c.englishFluency === 'Fluent') score += 2;
  else if (c.englishFluency === 'Moderate') score += 1;

  if (score >= 6) return 'Top Match (Green)';
  if (score >= 3) return 'Good Potential (Yellow)';
  return 'Backup / Review (Gray)';
}

function candidateToRow_(c) {
  return [
    c.candidateId,
    c.submittedDate,
    c.name,
    c.phone,
    c.whatsappLink,
    c.email,
    c.area,
    c.distanceBand,
    c.bestFitRole,
    c.programFit,
    c.qualification,
    c.preschoolTraining,
    c.experienceYears,
    c.previousSchools,
    c.languages,
    c.englishFluency,
    c.shiftFit,
    c.expectedSalary,
    c.matchTier,
    c.hiringStage,
    c.interviewScore,
    c.knowsLocalParents,
    c.notes,
    c.cvLink,
    c.sourceFile,
    c.duplicateCheck
  ];
}

function listCandidates_() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ensureMainSheet_(ss);
  if (sheet.getLastRow() <= 1) return [];
  const rows = sheet.getRange(2, 1, sheet.getLastRow() - 1, HEADERS.length).getValues();
  return rows.map((r, idx) => ({
    rowNumber: idx + 2,
    candidateId: r[0],
    submittedDate: r[1],
    name: r[2],
    phone: String(r[3] || ''),
    whatsappLink: r[4],
    email: r[5],
    area: r[6],
    distanceBand: r[7],
    bestFitRole: r[8],
    programFit: r[9],
    qualification: r[10],
    preschoolTraining: r[11],
    experienceYears: r[12],
    previousSchools: r[13],
    languages: r[14],
    englishFluency: r[15],
    shiftFit: r[16],
    expectedSalary: r[17],
    matchTier: r[18],
    hiringStage: r[19],
    interviewScore: r[20],
    knowsLocalParents: r[21],
    notes: r[22],
    cvLink: r[23],
    sourceFile: r[24],
    duplicateCheck: r[25]
  }));
}

function ensureMainSheet_(ss) {
  let sheet = ss.getSheetByName(CONFIG.SHEET_NAME);
  if (!sheet) {
    sheet = ss.insertSheet(CONFIG.SHEET_NAME);
  }
  if (sheet.getLastRow() === 0) {
    sheet.appendRow(HEADERS);
    const headerRange = sheet.getRange(1, 1, 1, HEADERS.length);
    headerRange.setBackground('#0D2B6B')
      .setFontColor('#FFFFFF')
      .setFontWeight('bold')
      .setWrap(true);
    sheet.setFrozenRows(1);
    sheet.setColumnWidths(1, HEADERS.length, 150);
    sheet.setColumnWidth(14, 240);
    sheet.setColumnWidth(23, 240);
    sheet.setColumnWidth(24, 220);
  }
  return sheet;
}

function ensureSummarySheet_(ss) {
  let summary = ss.getSheetByName(CONFIG.SUMMARY_SHEET_NAME);
  if (!summary) {
    summary = ss.insertSheet(CONFIG.SUMMARY_SHEET_NAME);
  }
  if (summary.getLastRow() === 0) {
    const s = CONFIG.SHEET_NAME;
    const rows = [
      ['Hugs and Giggles® — Teacher Hiring Summary', ''],
      ['Total CVs Collected', `=COUNTA(${s}!A2:A)`],
      ['Unique CVs', `=COUNTIF(${s}!Z2:Z, "Unique")`],
      ['Possible Duplicates', `=COUNTIF(${s}!Z2:Z, "Possible Duplicate")`],
      ['', ''],
      ['By Match Tier', 'Count'],
      ['Top Match (Green)', `=COUNTIF(${s}!S2:S, "Top Match (Green)")`],
      ['Good Potential (Yellow)', `=COUNTIF(${s}!S2:S, "Good Potential (Yellow)")`],
      ['Backup / Review (Gray)', `=COUNTIF(${s}!S2:S, "Backup / Review (Gray)")`],
      ['', ''],
      ['By Best Fit Role', 'Count'],
      ['Lead Pre-Primary Teacher', `=COUNTIF(${s}!I2:I, "Lead Pre-Primary Teacher")`],
      ['Assistant Teacher', `=COUNTIF(${s}!I2:I, "Assistant Teacher")`],
      ['Day Care Caregiver', `=COUNTIF(${s}!I2:I, "Day Care Caregiver")`],
      ['Activity / Art Teacher', `=COUNTIF(${s}!I2:I, "Activity / Art Teacher")`],
      ['Admin / Coordinator', `=COUNTIF(${s}!I2:I, "Admin / Coordinator")`],
      ['', ''],
      ['By Hiring Stage', 'Count'],
      ['New CV', `=COUNTIF(${s}!T2:T, "New CV")`],
      ['Shortlisted', `=COUNTIF(${s}!T2:T, "Shortlisted")`],
      ['Call Done', `=COUNTIF(${s}!T2:T, "Call Done")`],
      ['Demo Scheduled', `=COUNTIF(${s}!T2:T, "Demo Scheduled")`],
      ['Selected', `=COUNTIF(${s}!T2:T, "Selected")`],
      ['Backup Pool', `=COUNTIF(${s}!T2:T, "Backup Pool")`],
      ['', ''],
      ['By Distance from Kasindra', 'Count'],
      ['< 5 km (Kasindra / Local)', `=COUNTIF(${s}!H2:H, "< 5 km (Kasindra / Local)")`],
      ['5–10 km', `=COUNTIF(${s}!H2:H, "5–10 km")`],
      ['10+ km', `=COUNTIF(${s}!H2:H, "10+ km")`]
    ];
    summary.getRange(1, 1, rows.length, 2).setValues(rows);
    summary.getRange(1, 1, 1, 2).setBackground('#0D2B6B').setFontColor('#FFFFFF').setFontWeight('bold');
    summary.getRange(6, 1, 1, 2).setBackground('#F97316').setFontColor('#FFFFFF').setFontWeight('bold');
    summary.getRange(11, 1, 1, 2).setBackground('#0D2B6B').setFontColor('#FFFFFF').setFontWeight('bold');
    summary.getRange(18, 1, 1, 2).setBackground('#0D2B6B').setFontColor('#FFFFFF').setFontWeight('bold');
    summary.getRange(26, 1, 1, 2).setBackground('#16A34A').setFontColor('#FFFFFF').setFontWeight('bold');
    summary.setColumnWidth(1, 260);
    summary.setColumnWidth(2, 120);
  }
  return summary;
}

function ensureDriveFolder_() {
  const folders = DriveApp.getFoldersByName(CONFIG.DRIVE_FOLDER_NAME);
  if (folders.hasNext()) return folders.next();
  return DriveApp.createFolder(CONFIG.DRIVE_FOLDER_NAME);
}

function styleRow_(sheet, rowNum, matchTier) {
  const cell = sheet.getRange(rowNum, 19); // Match Tier column S
  if (matchTier === 'Top Match (Green)') {
    cell.setBackground('#DCFCE7').setFontColor('#166534').setFontWeight('bold');
  } else if (matchTier === 'Good Potential (Yellow)') {
    cell.setBackground('#FEF9C3').setFontColor('#854D0E').setFontWeight('bold');
  } else {
    cell.setBackground('#F1F5F9').setFontColor('#475569').setFontWeight('bold');
  }
}

function sendEmailAlert_(c) {
  try {
    const subject = 'New Teacher CV Saved: ' + c.name + ' (' + c.bestFitRole + ' • ' + c.matchTier + ')';
    const body = [
      'New Teacher CV extracted & saved in H&G Teacher Hiring 2027-28:',
      '',
      'Name: ' + c.name,
      'Phone: ' + c.phone + ' (' + c.whatsappLink + ')',
      'Area / Distance: ' + c.area + ' (' + c.distanceBand + ')',
      'Best Fit Role: ' + c.bestFitRole + ' (' + c.programFit + ')',
      'Qualification: ' + c.qualification + ' | Preschool Training: ' + c.preschoolTraining,
      'Experience: ' + c.experienceYears,
      'Match Tier: ' + c.matchTier,
      'Original CV: ' + c.cvLink,
      '',
      'Notes: ' + c.notes
    ].join('\n');
    MailApp.sendEmail(CONFIG.SCHOOL_EMAIL, subject, body);
  } catch (e) {
    // Do not block CV upload if email quota fails
  }
}

function cleanPhone_(p) {
  const digits = String(p || '').replace(/\D/g, '');
  if (digits.length >= 10) return digits.slice(-10);
  return digits;
}

function buildWhatsAppLink_(p) {
  const d = cleanPhone_(p);
  if (d.length === 10) return 'https://wa.me/91' + d;
  return '';
}

function sanitizeFileName_(name) {
  return String(name || 'Resume').replace(/[^\w.\- ()]/g, '_');
}

function jsonResponse_(obj) {
  return ContentService
    .createTextOutput(JSON.stringify(obj))
    .setMimeType(ContentService.MimeType.JSON);
}
