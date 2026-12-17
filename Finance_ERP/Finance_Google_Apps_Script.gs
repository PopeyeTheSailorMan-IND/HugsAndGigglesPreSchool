/**
 * Hugs and Giggles — All-in-One Finance, Accounting, Fees & Admissions Suite (AY 2027-28)
 * ---------------------------------------------------------------------------------------
 * School: Hugs and Giggles Pre-Primary School & Day Care Facility
 * Address: Hall 2, 2nd Floor, Parthvi Prime, Opp. Kasindra Gate, Kasindra, Ahmedabad - 382210
 * Phone / WhatsApp: +91 85117 41151 | Email: hugsandgigglesahmd@gmail.com
 * Cost: Rs. 0/month (100% Google Sheets + Apps Script)
 *
 * SETUP (5 Minutes under hugsandgigglesahmd@gmail.com):
 * 1. Create or open Google Sheet "H&G Admissions & Finance 2027-28" under hugsandgigglesahmd@gmail.com
 * 2. Extensions -> Apps Script -> paste this entire file -> Save.
 * 3. Project Settings (gear) -> Script Properties -> Add:
 *      STAFF_PIN = your chosen 4-6 digit PIN (default if omitted: 2027)
 * 4. Select "setupAllSheets" in top toolbar -> Run once -> approve permissions.
 * 5. Deploy -> New deployment -> Type: Web app -> Execute as: Me | Who has access: Anyone.
 * 6. Copy the Web App URL into H&G_Finance_Suite.html (Settings / Connect).
 */

const FIN_CONFIG = {
  ADMISSIONS_SHEET: 'Admissions_Data',
  STUDENTS_SHEET: 'Students_Fees',
  RECEIPTS_SHEET: 'Fee_Receipts',
  EXPENSES_SHEET: 'Expenses_Ledger',
  QUOTATIONS_SHEET: 'Vendor_Quotations',
  SALARIES_SHEET: 'Salaries_Staff',
  CAPITAL_SHEET: 'Capital_Accounts',
  SETTINGS_SHEET: 'Finance_Settings',
  ACC_SUMMARY_SHEET: 'Accounting_Summary',
  ADM_SUMMARY_SHEET: 'Summary_Dashboard',
  CHECKLIST_SHEET: 'Launch_Checklist',
  SCHOOL_EMAIL: 'hugsandgigglesahmd@gmail.com',
  SEND_EMAIL_ALERTS: true,
  DEFAULT_PIN: '2027'
};

const ADM_HEADERS = [
  'Inquiry No.', 'Inquiry Date', 'Submitted At', 'Child Name', 'Child DOB', 'Gender',
  'NEP Eligible Program', 'Program Opted', 'Previous School', 'Father Name', 'Mother Name',
  'Primary / WA No.', '1-Tap WhatsApp Link', 'Alternate No.', 'Residential Address',
  'Lead Source', 'Preferred Visit Date/Time', 'Early-Bird Rs.2,000 OFF Discussed?',
  'Fee Quote Given', 'Transport / Day Care & Notes', 'Lead Status / Outcome',
  'Next Follow-Up Date', 'FU1 Date', 'FU1 By', 'FU1 Mode', 'FU1 Remarks',
  'FU2 Date', 'FU2 By', 'FU2 Mode', 'FU2 Remarks', 'FU3 Date', 'FU3 By',
  'FU3 Mode', 'FU3 Remarks', 'Final Outcome Remarks', 'Updated At', 'Sync Key'
];

const STUDENT_HEADERS = [
  'Student ID', 'Admission Date', 'Linked Inquiry No.', 'Child Name', 'Program',
  'Father Name', 'Mother Name', 'Primary / WA No.', 'Base Annual Fee',
  'Day Care Add-on', 'Transport / Extra', 'Early-Bird Discount', 'Custom Discount',
  'Custom Discount Reason', 'Net Payable', 'Total Paid', 'Pending Balance',
  'Instalments Plan JSON', 'Status', 'Updated At', 'Sync Key'
];

const RECEIPT_HEADERS = [
  'Receipt No.', 'Receipt Date', 'Student ID', 'Child Name', 'Program',
  'Payment For / Head', 'Payment Mode', 'Txn / Cheque Ref', 'Amount',
  'GST % (Optional)', 'Remarks', 'Status', 'Created At', 'Sync Key'
];

const EXPENSE_HEADERS = [
  'Expense No.', 'Expense Date', 'Phase', 'Category', 'Description / Item',
  'Vendor / Payee', 'Payment Source', 'Paid By (Owner/Partner)', 'Amount',
  'GST Amount', 'Reimbursement Status', 'Bill Ref / Notes', 'Status',
  'Payment Stage', 'Total Quote', 'Linked Quote No.', 'Updated At', 'Sync Key'
];

const QUOTATION_HEADERS = [
  'Quote No.', 'Quote Date', 'Phase', 'Category', 'Vendor Name', 'Vendor Phone',
  'Work / Item Scope', 'Quoted Amount', 'Status', 'Notes', 'Updated At', 'Sync Key'
];

const SALARY_HEADERS = [
  'Salary ID', 'Salary Month', 'Paid Date', 'Staff Name', 'Role',
  'Base Salary', 'Bonus / Extra', 'Deduction / Advance', 'Net Paid',
  'Payment Source', 'Notes', 'Status', 'Updated At', 'Sync Key'
];

const CAPITAL_HEADERS = [
  'Entry ID', 'Date', 'Person / Partner Name', 'Entry Type', 'Payment Mode',
  'Amount', 'Notes', 'Status', 'Updated At', 'Sync Key'
];

function setupSheets() {
  return setupAllSheets();
}

function setupAllSheets() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  ensureTableSheet_(ss, FIN_CONFIG.ADMISSIONS_SHEET, ADM_HEADERS, '#0D2B6B');
  ensureTableSheet_(ss, FIN_CONFIG.STUDENTS_SHEET, STUDENT_HEADERS, '#0D2B6B');
  ensureTableSheet_(ss, FIN_CONFIG.RECEIPTS_SHEET, RECEIPT_HEADERS, '#16A34A');
  ensureTableSheet_(ss, FIN_CONFIG.EXPENSES_SHEET, EXPENSE_HEADERS, '#F97316');
  ensureTableSheet_(ss, FIN_CONFIG.QUOTATIONS_SHEET, QUOTATION_HEADERS, '#0D2B6B');
  ensureTableSheet_(ss, FIN_CONFIG.SALARIES_SHEET, SALARY_HEADERS, '#0EA5E9');
  ensureTableSheet_(ss, FIN_CONFIG.CAPITAL_SHEET, CAPITAL_HEADERS, '#7C3AED');
  ensureSettingsSheet_(ss);
  ensureAccountingSummarySheet_(ss);
  ensureAdmSummarySheet_(ss);
  ensureChecklistSheet_(ss);
  SpreadsheetApp.flush();
  return {
    ok: true,
    message: 'All H&G Admissions, Fees, Expenses, Salaries, Capital & Accounting tabs initialized!'
  };
}

function doGet(e) {
  try {
    const action = (e && e.parameter && e.parameter.action) ? e.parameter.action : 'health';
    if (action === 'list') {
      assertPin_((e && e.parameter) ? e.parameter.pin : '');
      return jsonOut_({ ok: true, leads: listAdmissions_() });
    }
    if (action === 'pull_all') {
      assertPin_((e && e.parameter) ? e.parameter.pin : '');
      return jsonOut_(pullAllPayload_());
    }
    return jsonOut_({
      ok: true,
      app: 'Hugs and Giggles Finance, Accounting, Fees & Admissions Suite',
      academicYear: '2027-28',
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
    const action = body.action || 'health';

    if (action === 'submit_inquiry') {
      return jsonOut_(saveInquiryRecord_(body, false));
    }

    assertPin_(body.pin);

    if (action === 'verify_pin' || action === 'pull_all') {
      return jsonOut_(pullAllPayload_());
    }
    if (action === 'list') {
      return jsonOut_({
        ok: true,
        leads: listAdmissions_(),
        serverTime: nowFormatted_()
      });
    }
    if (action === 'setup') {
      return jsonOut_(setupAllSheets());
    }
    if (action === 'save_inquiry' || action === 'update_followup') {
      return jsonOut_(saveInquiryRecord_(body.record || body, action === 'save_inquiry'));
    }
    if (action === 'sync_batch') {
      const records = Array.isArray(body.records) ? body.records : [];
      for (let i = 0; i < records.length; i++) saveInquiryRecord_(records[i], false);
      return jsonOut_({ ok: true, syncedCount: records.length, leads: listAdmissions_() });
    }
    if (action === 'save_student') {
      const res = upsertStudent_(body.record || body);
      return jsonOut_(Object.assign({ ok: true }, res));
    }
    if (action === 'save_receipt') {
      const res = upsertReceipt_(body.record || body, true);
      return jsonOut_(Object.assign({ ok: true }, res));
    }
    if (action === 'save_expense') {
      const res = upsertExpense_(body.record || body, true);
      return jsonOut_(Object.assign({ ok: true }, res));
    }
    if (action === 'save_quotation') {
      const res = upsertQuotation_(body.record || body);
      return jsonOut_(Object.assign({ ok: true }, res));
    }
    if (action === 'save_salary') {
      const res = upsertSalary_(body.record || body);
      return jsonOut_(Object.assign({ ok: true }, res));
    }
    if (action === 'save_capital') {
      const res = upsertCapital_(body.record || body);
      return jsonOut_(Object.assign({ ok: true }, res));
    }
    if (action === 'save_settings') {
      saveSettingsObj_(body.settings || {});
      return jsonOut_({ ok: true, updatedAt: nowFormatted_() });
    }
    if (action === 'sync_all') {
      const lock = LockService.getScriptLock();
      lock.waitLock(10000);
      try {
        const data = body.data || {};
        if (Array.isArray(data.inquiries)) {
          data.inquiries.forEach(r => saveInquiryRecord_(r, false));
        }
        if (Array.isArray(data.students)) {
          data.students.forEach(r => upsertStudent_(r));
        }
        if (Array.isArray(data.receipts)) {
          data.receipts.forEach(r => upsertReceipt_(r, false));
        }
        if (Array.isArray(data.expenses)) {
          data.expenses.forEach(r => upsertExpense_(r, false));
        }
        if (Array.isArray(data.quotations)) {
          data.quotations.forEach(r => upsertQuotation_(r));
        }
        if (Array.isArray(data.salaries)) {
          data.salaries.forEach(r => upsertSalary_(r));
        }
        if (Array.isArray(data.capital)) {
          data.capital.forEach(r => upsertCapital_(r));
        }
        if (body.pushSettings && data.settings && typeof data.settings === 'object') {
          saveSettingsObj_(data.settings);
        }
        SpreadsheetApp.flush();
        return jsonOut_(pullAllPayload_());
      } finally {
        lock.releaseLock();
      }
    }

    return jsonOut_({ ok: false, error: 'Unknown action: ' + action });
  } catch (err) {
    return jsonOut_({ ok: false, error: err.message || String(err) });
  }
}

function getConfiguredPin_() {
  const props = PropertiesService.getScriptProperties();
  const pin = props.getProperty('FOUNDER_PIN') || props.getProperty('STAFF_PIN') || FIN_CONFIG.DEFAULT_PIN;
  return String(pin).trim();
}

function assertPin_(providedPin) {
  const expected = getConfiguredPin_();
  const actual = String(providedPin || '').trim();
  if (!actual || actual !== expected) {
    throw new Error('INVALID_PIN: Incorrect PIN. Check STAFF_PIN / FOUNDER_PIN in Script Properties (default: 2027).');
  }
}

function pullAllPayload_() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  ensureAccountingSummarySheet_(ss);
  return {
    ok: true,
    serverTime: nowFormatted_(),
    inquiries: listAdmissions_(),
    students: listStudents_(),
    receipts: listReceipts_(),
    expenses: listExpenses_(),
    quotations: listQuotations_(),
    salaries: listSalaries_(),
    capital: listCapital_(),
    settings: readSettingsObj_()
  };
}

/* ==================== ADMISSIONS (COMPATIBLE WITH H&G STAFF DESK) ==================== */
function saveInquiryRecord_(rec, sendAlert) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ensureTableSheet_(ss, FIN_CONFIG.ADMISSIONS_SHEET, ADM_HEADERS, '#0D2B6B');
  const nowStr = nowFormatted_();
  const todayStr = todayIso_();

  const syncKey = String(rec.syncKey || rec.clientSyncId || '').trim();
  const rowIdx = findRow_(sheet, 37, syncKey, 1, rec.inquiryNo);

  let inquiryNo = String(rec.inquiryNo || '').trim();
  if (!inquiryNo) {
    inquiryNo = 'HG-INQ-' + String(Math.max(1, sheet.getLastRow())).padStart(3, '0');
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
  const finalSyncKey = syncKey || ('INQ-' + inquiryNo + '-' + new Date().getTime());

  const rowValues = [
    inquiryNo, rec.inquiryDate || todayStr, rec.submittedAt || nowStr,
    rec.childName || '', rec.childDob || '', rec.gender || '',
    rec.eligibleProgram || '', programText, rec.previousSchool || '',
    rec.fatherName || '', rec.motherName || '',
    phoneClean || String(rec.primaryPhone || ''), waLink,
    altClean || String(rec.alternatePhone || ''), rec.address || '',
    rec.leadSource || 'Walk-in', rec.preferredVisit || '',
    rec.earlyBirdDiscussed || 'Not Yet', rec.feeQuote || '',
    rec.notes || '', status, rec.nextFollowUpDate || '',
    fu1.date || '', fu1.by || '', fu1.mode || '', fu1.remarks || '',
    fu2.date || '', fu2.by || '', fu2.mode || '', fu2.remarks || '',
    fu3.date || '', fu3.by || '', fu3.mode || '', fu3.remarks || '',
    rec.outcomeRemarks || '', nowStr, finalSyncKey
  ];

  upsertRow_(sheet, rowIdx, rowValues, 3);
  if (sendAlert && rowIdx <= 1 && FIN_CONFIG.SEND_EMAIL_ALERTS) {
    sendSafeEmail_('New Inquiry (' + inquiryNo + '): ' + (rec.childName || ''),
      'Child: ' + (rec.childName || '') + '\nProgram: ' + programText + '\nPhone: ' + phoneClean);
  }
  return { inquiryNo: inquiryNo, syncKey: finalSyncKey, updatedAt: nowStr };
}

function listAdmissions_() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ensureTableSheet_(ss, FIN_CONFIG.ADMISSIONS_SHEET, ADM_HEADERS, '#0D2B6B');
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

/* ==================== STUDENTS & FEES ==================== */
function upsertStudent_(rec) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ensureTableSheet_(ss, FIN_CONFIG.STUDENTS_SHEET, STUDENT_HEADERS, '#0D2B6B');
  const nowStr = nowFormatted_();
  const syncKey = String(rec.syncKey || '').trim();
  const rowIdx = findRow_(sheet, 21, syncKey, 1, rec.studentId);

  let studentId = String(rec.studentId || '').trim();
  if (!studentId) {
    studentId = 'HG-STU-' + String(Math.max(1, sheet.getLastRow())).padStart(3, '0');
  }
  const finalSyncKey = syncKey || ('STU-' + studentId + '-' + new Date().getTime());
  const baseFee = num_(rec.baseFee);
  const dayCareFee = num_(rec.dayCareFee);
  const extraFee = num_(rec.extraFee);
  const earlyBird = num_(rec.earlyBirdDiscount);
  const customDisc = num_(rec.customDiscount);
  const netPayable = Math.max(0, baseFee + dayCareFee + extraFee - earlyBird - customDisc);
  const totalPaid = num_(rec.totalPaid);
  const balance = Math.max(0, netPayable - totalPaid);

  const rowValues = [
    studentId,
    rec.admissionDate || todayIso_(),
    rec.linkedInquiryNo || '',
    rec.childName || '',
    rec.program || 'Playgroup',
    rec.fatherName || '',
    rec.motherName || '',
    cleanPhone_(rec.phone || ''),
    baseFee,
    dayCareFee,
    extraFee,
    earlyBird,
    customDisc,
    rec.customDiscountReason || '',
    netPayable,
    totalPaid,
    balance,
    JSON.stringify(rec.instalments || []),
    rec.status || 'Active',
    nowStr,
    finalSyncKey
  ];
  upsertRow_(sheet, rowIdx, rowValues, 0);
  return { studentId: studentId, syncKey: finalSyncKey, updatedAt: nowStr };
}

function listStudents_() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ensureTableSheet_(ss, FIN_CONFIG.STUDENTS_SHEET, STUDENT_HEADERS, '#0D2B6B');
  if (sheet.getLastRow() <= 1) return [];
  const rows = sheet.getRange(2, 1, sheet.getLastRow() - 1, STUDENT_HEADERS.length).getValues();
  return rows.map(r => {
    let inst = [];
    try { inst = JSON.parse(String(r[17] || '[]')); } catch (e) { inst = []; }
    return {
      studentId: String(r[0] || ''),
      admissionDate: formatSheetDate_(r[1]),
      linkedInquiryNo: String(r[2] || ''),
      childName: String(r[3] || ''),
      program: String(r[4] || ''),
      fatherName: String(r[5] || ''),
      motherName: String(r[6] || ''),
      phone: String(r[7] || ''),
      baseFee: num_(r[8]),
      dayCareFee: num_(r[9]),
      extraFee: num_(r[10]),
      earlyBirdDiscount: num_(r[11]),
      customDiscount: num_(r[12]),
      customDiscountReason: String(r[13] || ''),
      netPayable: num_(r[14]),
      totalPaid: num_(r[15]),
      balance: num_(r[16]),
      instalments: inst,
      status: String(r[18] || 'Active'),
      updatedAt: String(r[19] || ''),
      syncKey: String(r[20] || '')
    };
  }).reverse();
}

/* ==================== FEE RECEIPTS ==================== */
function upsertReceipt_(rec, sendAlert) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ensureTableSheet_(ss, FIN_CONFIG.RECEIPTS_SHEET, RECEIPT_HEADERS, '#16A34A');
  const nowStr = nowFormatted_();
  const syncKey = String(rec.syncKey || '').trim();
  const rowIdx = findRow_(sheet, 14, syncKey, 1, rec.receiptNo);

  let receiptNo = String(rec.receiptNo || '').trim();
  if (!receiptNo) {
    receiptNo = 'HG-2728-' + String(Math.max(1, sheet.getLastRow())).padStart(3, '0');
  }
  const finalSyncKey = syncKey || ('RCP-' + receiptNo + '-' + new Date().getTime());
  const amt = num_(rec.amount);

  const rowValues = [
    receiptNo,
    rec.receiptDate || todayIso_(),
    rec.studentId || '',
    rec.childName || '',
    rec.program || '',
    rec.paymentFor || 'Instalment 1',
    rec.paymentMode || 'UPI',
    rec.txnRef || '',
    amt,
    num_(rec.gstPercent),
    rec.remarks || '',
    rec.status || 'Active',
    rec.createdAt || nowStr,
    finalSyncKey
  ];
  upsertRow_(sheet, rowIdx, rowValues, 13);

  if (sendAlert && rowIdx <= 1 && FIN_CONFIG.SEND_EMAIL_ALERTS) {
    sendSafeEmail_('Fee Receipt (' + receiptNo + '): Rs.' + amt + ' from ' + (rec.childName || ''),
      'Receipt No.: ' + receiptNo + '\nChild: ' + (rec.childName || '') + '\nProgram: ' + (rec.program || '') +
      '\nHead: ' + (rec.paymentFor || '') + '\nAmount: Rs.' + amt + '\nMode: ' + (rec.paymentMode || ''));
  }
  return { receiptNo: receiptNo, syncKey: finalSyncKey, updatedAt: nowStr };
}

function listReceipts_() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ensureTableSheet_(ss, FIN_CONFIG.RECEIPTS_SHEET, RECEIPT_HEADERS, '#16A34A');
  if (sheet.getLastRow() <= 1) return [];
  const rows = sheet.getRange(2, 1, sheet.getLastRow() - 1, RECEIPT_HEADERS.length).getValues();
  return rows.map(r => ({
    receiptNo: String(r[0] || ''),
    receiptDate: formatSheetDate_(r[1]),
    studentId: String(r[2] || ''),
    childName: String(r[3] || ''),
    program: String(r[4] || ''),
    paymentFor: String(r[5] || ''),
    paymentMode: String(r[6] || ''),
    txnRef: String(r[7] || ''),
    amount: num_(r[8]),
    gstPercent: num_(r[9]),
    remarks: String(r[10] || ''),
    status: String(r[11] || 'Active'),
    createdAt: String(r[12] || ''),
    syncKey: String(r[13] || '')
  })).reverse();
}

/* ==================== EXPENSES & PRE-LAUNCH ==================== */
function upsertExpense_(rec, sendAlert) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ensureTableSheet_(ss, FIN_CONFIG.EXPENSES_SHEET, EXPENSE_HEADERS, '#F97316');
  const nowStr = nowFormatted_();
  const syncKey = String(rec.syncKey || '').trim();
  const rowIdx = findRow_(sheet, 18, syncKey, 1, rec.expenseNo);

  let expenseNo = String(rec.expenseNo || '').trim();
  if (!expenseNo) {
    expenseNo = 'EXP-' + String(Math.max(1, sheet.getLastRow())).padStart(3, '0');
  }
  const finalSyncKey = syncKey || ('EXP-' + expenseNo + '-' + new Date().getTime());
  const amt = num_(rec.amount);

  const rowValues = [
    expenseNo,
    rec.expenseDate || todayIso_(),
    rec.phase || 'Pre-Launch Setup',
    rec.category || 'Other',
    rec.description || '',
    rec.vendor || '',
    rec.paymentSource || 'School Bank',
    rec.paidBy || 'Harsha Lakhani',
    amt,
    num_(rec.gstAmount),
    rec.reimbursementStatus || 'N/A',
    rec.billRef || '',
    rec.status || 'Active',
    rec.paymentStage || 'Full / Final Bill',
    num_(rec.totalQuote),
    rec.linkedQuoteNo || '',
    nowStr,
    finalSyncKey
  ];
  upsertRow_(sheet, rowIdx, rowValues, 0);

  if (sendAlert && rowIdx <= 1 && amt >= 5000 && FIN_CONFIG.SEND_EMAIL_ALERTS) {
    sendSafeEmail_('Expense Alert (' + expenseNo + '): Rs.' + amt + ' — ' + (rec.category || ''),
      'Phase: ' + (rec.phase || '') + '\nCategory: ' + (rec.category || '') + '\nItem: ' + (rec.description || '') +
      '\nStage: ' + (rec.paymentStage || 'Full / Final Bill') + '\nAmount: Rs.' + amt +
      '\nSource: ' + (rec.paymentSource || '') + '\nPaid By: ' + (rec.paidBy || ''));
  }
  return { expenseNo: expenseNo, syncKey: finalSyncKey, updatedAt: nowStr };
}

function listExpenses_() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ensureTableSheet_(ss, FIN_CONFIG.EXPENSES_SHEET, EXPENSE_HEADERS, '#F97316');
  if (sheet.getLastRow() <= 1) return [];
  const rows = sheet.getRange(2, 1, sheet.getLastRow() - 1, EXPENSE_HEADERS.length).getValues();
  return rows.map(r => ({
    expenseNo: String(r[0] || ''),
    expenseDate: formatSheetDate_(r[1]),
    phase: String(r[2] || 'Pre-Launch Setup'),
    category: String(r[3] || ''),
    description: String(r[4] || ''),
    vendor: String(r[5] || ''),
    paymentSource: String(r[6] || ''),
    paidBy: String(r[7] || ''),
    amount: num_(r[8]),
    gstAmount: num_(r[9]),
    reimbursementStatus: String(r[10] || 'N/A'),
    billRef: String(r[11] || ''),
    status: String(r[12] || 'Active'),
    paymentStage: String(r[13] || 'Full / Final Bill'),
    totalQuote: num_(r[14]),
    linkedQuoteNo: String(r[15] || ''),
    updatedAt: String(r[16] || ''),
    syncKey: String(r[17] || '')
  })).reverse();
}

/* ==================== VENDOR QUOTATIONS ==================== */
function upsertQuotation_(rec) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ensureTableSheet_(ss, FIN_CONFIG.QUOTATIONS_SHEET, QUOTATION_HEADERS, '#0D2B6B');
  const nowStr = nowFormatted_();
  const syncKey = String(rec.syncKey || '').trim();
  const rowIdx = findRow_(sheet, 12, syncKey, 1, rec.quoteNo);

  let quoteNo = String(rec.quoteNo || '').trim();
  if (!quoteNo) {
    quoteNo = 'QTN-' + String(Math.max(1, sheet.getLastRow())).padStart(3, '0');
  }
  const finalSyncKey = syncKey || ('QTN-' + quoteNo + '-' + new Date().getTime());

  const rowValues = [
    quoteNo,
    rec.quoteDate || todayIso_(),
    rec.phase || 'Pre-Launch Setup',
    rec.category || 'Other',
    rec.vendor || '',
    cleanPhone_(rec.vendorPhone || ''),
    rec.scope || '',
    num_(rec.quotedAmount),
    rec.status || 'Approved',
    rec.notes || '',
    nowStr,
    finalSyncKey
  ];
  upsertRow_(sheet, rowIdx, rowValues, 0);
  return { quoteNo: quoteNo, syncKey: finalSyncKey, updatedAt: nowStr };
}

function listQuotations_() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ensureTableSheet_(ss, FIN_CONFIG.QUOTATIONS_SHEET, QUOTATION_HEADERS, '#0D2B6B');
  if (sheet.getLastRow() <= 1) return [];
  const rows = sheet.getRange(2, 1, sheet.getLastRow() - 1, QUOTATION_HEADERS.length).getValues();
  return rows.map(r => ({
    quoteNo: String(r[0] || ''),
    quoteDate: formatSheetDate_(r[1]),
    phase: String(r[2] || 'Pre-Launch Setup'),
    category: String(r[3] || ''),
    vendor: String(r[4] || ''),
    vendorPhone: String(r[5] || ''),
    scope: String(r[6] || ''),
    quotedAmount: num_(r[7]),
    status: String(r[8] || 'Approved'),
    notes: String(r[9] || ''),
    updatedAt: String(r[10] || ''),
    syncKey: String(r[11] || '')
  })).reverse();
}

/* ==================== SALARIES & STAFF ==================== */
function upsertSalary_(rec) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ensureTableSheet_(ss, FIN_CONFIG.SALARIES_SHEET, SALARY_HEADERS, '#0EA5E9');
  const nowStr = nowFormatted_();
  const syncKey = String(rec.syncKey || '').trim();
  const rowIdx = findRow_(sheet, 14, syncKey, 1, rec.salaryId);

  let salaryId = String(rec.salaryId || '').trim();
  if (!salaryId) {
    salaryId = 'SAL-' + String(Math.max(1, sheet.getLastRow())).padStart(3, '0');
  }
  const finalSyncKey = syncKey || ('SAL-' + salaryId + '-' + new Date().getTime());
  const base = num_(rec.baseSalary);
  const bonus = num_(rec.bonus);
  const ded = num_(rec.deduction);
  const netPaid = Math.max(0, base + bonus - ded);

  const rowValues = [
    salaryId,
    rec.salaryMonth || '',
    rec.paidDate || todayIso_(),
    rec.staffName || '',
    rec.role || '',
    base,
    bonus,
    ded,
    netPaid,
    rec.paymentSource || 'School Bank',
    rec.notes || '',
    rec.status || 'Active',
    nowStr,
    finalSyncKey
  ];
  upsertRow_(sheet, rowIdx, rowValues, 0);
  return { salaryId: salaryId, syncKey: finalSyncKey, updatedAt: nowStr };
}

function listSalaries_() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ensureTableSheet_(ss, FIN_CONFIG.SALARIES_SHEET, SALARY_HEADERS, '#0EA5E9');
  if (sheet.getLastRow() <= 1) return [];
  const rows = sheet.getRange(2, 1, sheet.getLastRow() - 1, SALARY_HEADERS.length).getValues();
  return rows.map(r => ({
    salaryId: String(r[0] || ''),
    salaryMonth: String(r[1] || ''),
    paidDate: formatSheetDate_(r[2]),
    staffName: String(r[3] || ''),
    role: String(r[4] || ''),
    baseSalary: num_(r[5]),
    bonus: num_(r[6]),
    deduction: num_(r[7]),
    netPaid: num_(r[8]),
    paymentSource: String(r[9] || ''),
    notes: String(r[10] || ''),
    status: String(r[11] || 'Active'),
    updatedAt: String(r[12] || ''),
    syncKey: String(r[13] || '')
  })).reverse();
}

/* ==================== CAPITAL & PARTNER LEDGER ==================== */
function upsertCapital_(rec) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ensureTableSheet_(ss, FIN_CONFIG.CAPITAL_SHEET, CAPITAL_HEADERS, '#7C3AED');
  const nowStr = nowFormatted_();
  const syncKey = String(rec.syncKey || '').trim();
  const rowIdx = findRow_(sheet, 10, syncKey, 1, rec.entryId);

  let entryId = String(rec.entryId || '').trim();
  if (!entryId) {
    entryId = 'CAP-' + String(Math.max(1, sheet.getLastRow())).padStart(3, '0');
  }
  const finalSyncKey = syncKey || ('CAP-' + entryId + '-' + new Date().getTime());

  const rowValues = [
    entryId,
    rec.date || todayIso_(),
    rec.personName || 'Harsha Lakhani',
    rec.entryType || 'Capital Introduced',
    rec.paymentMode || 'School Bank',
    num_(rec.amount),
    rec.notes || '',
    rec.status || 'Active',
    nowStr,
    finalSyncKey
  ];
  upsertRow_(sheet, rowIdx, rowValues, 0);
  return { entryId: entryId, syncKey: finalSyncKey, updatedAt: nowStr };
}

function listCapital_() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ensureTableSheet_(ss, FIN_CONFIG.CAPITAL_SHEET, CAPITAL_HEADERS, '#7C3AED');
  if (sheet.getLastRow() <= 1) return [];
  const rows = sheet.getRange(2, 1, sheet.getLastRow() - 1, CAPITAL_HEADERS.length).getValues();
  return rows.map(r => ({
    entryId: String(r[0] || ''),
    date: formatSheetDate_(r[1]),
    personName: String(r[2] || ''),
    entryType: String(r[3] || ''),
    paymentMode: String(r[4] || ''),
    amount: num_(r[5]),
    notes: String(r[6] || ''),
    status: String(r[7] || 'Active'),
    updatedAt: String(r[8] || ''),
    syncKey: String(r[9] || '')
  })).reverse();
}

/* ==================== SETTINGS & SUMMARIES ==================== */
function ensureSettingsSheet_(ss) {
  let s = ss.getSheetByName(FIN_CONFIG.SETTINGS_SHEET);
  if (!s) s = ss.insertSheet(FIN_CONFIG.SETTINGS_SHEET);
  if (s.getLastRow() === 0) {
    s.appendRow(['Key', 'Value']);
    s.appendRow(['settings_json', JSON.stringify({
      entityType: 'Proprietorship',
      gstEnabled: false,
      gstin: '',
      partners: ['Harsha Lakhani'],
      staffRoster: []
    })]);
    s.getRange(1, 1, 1, 2).setBackground('#0D2B6B').setFontColor('#FFFFFF').setFontWeight('bold');
  }
  return s;
}

function readSettingsObj_() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const s = ensureSettingsSheet_(ss);
  const val = s.getRange(2, 2).getValue();
  try { return JSON.parse(String(val || '{}')); } catch (e) { return {}; }
}

function saveSettingsObj_(obj) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const s = ensureSettingsSheet_(ss);
  s.getRange(2, 1).setValue('settings_json');
  s.getRange(2, 2).setValue(JSON.stringify(obj || {}));
}

function ensureAccountingSummarySheet_(ss) {
  let sum = ss.getSheetByName(FIN_CONFIG.ACC_SUMMARY_SHEET);
  if (!sum) sum = ss.insertSheet(FIN_CONFIG.ACC_SUMMARY_SHEET);
  if (sum.getLastRow() === 0) {
    const rcp = FIN_CONFIG.RECEIPTS_SHEET;
    const stu = FIN_CONFIG.STUDENTS_SHEET;
    const exp = FIN_CONFIG.EXPENSES_SHEET;
    const sal = FIN_CONFIG.SALARIES_SHEET;
    const cap = FIN_CONFIG.CAPITAL_SHEET;

    const rows = [
      ['Hugs and Giggles — Live Accounting & Cash Control (AY 2027-28)', 'Amount (INR)'],
      ['Total Fee Receivable (Net After Discounts)', `=SUMIF(${stu}!S2:S,"Active",${stu}!O2:O)`],
      ['Total Fees Collected (Active Receipts)', `=SUMIF(${rcp}!L2:L,"Active",${rcp}!I2:I)`],
      ['Total Pending Student Fees', `=B2-B3`],
      ['', ''],
      ['EXPENSES & SALARIES', 'Amount (INR)'],
      ['Pre-Launch Setup Expenses', `=SUMIFS(${exp}!I2:I,${exp}!M2:M,"Active",${exp}!C2:C,"Pre-Launch Setup")`],
      ['Monthly Operating Expenses', `=SUMIFS(${exp}!I2:I,${exp}!M2:M,"Active",${exp}!C2:C,"Monthly Operations")`],
      ['Total Staff Salaries Paid', `=SUMIF(${sal}!L2:L,"Active",${sal}!I2:I)`],
      ['Total All Expenses + Salaries', `=B7+B8+B9`],
      ['', ''],
      ['CASH BOX & BANK RECONCILIATION', 'Amount (INR)'],
      ['Cash Box — Fees + Capital + Loan In', `=SUMIFS(${rcp}!I2:I,${rcp}!L2:L,"Active",${rcp}!G2:G,"Cash Box")+SUMIFS(${cap}!F2:F,${cap}!H2:H,"Active",${cap}!D2:D,"Capital Introduced",${cap}!E2:E,"Cash Box")+SUMIFS(${cap}!F2:F,${cap}!H2:H,"Active",${cap}!D2:D,"Loan Received",${cap}!E2:E,"Cash Box")`],
      ['Cash Box — Expenses + Salaries + Drawings + Loan Repay Out', `=SUMIFS(${exp}!I2:I,${exp}!M2:M,"Active",${exp}!G2:G,"Cash Box")+SUMIFS(${sal}!I2:I,${sal}!L2:L,"Active",${sal}!J2:J,"Cash Box")+SUMIFS(${cap}!F2:F,${cap}!H2:H,"Active",${cap}!D2:D,"<>Capital Introduced",${cap}!D2:D,"<>Loan Received",${cap}!E2:E,"Cash Box")`],
      ['EXACT CASH IN DRAWER BALANCE', `=B13-B14`],
      ['School Bank & UPI — Fees + Capital + Loan In', `=SUMIFS(${rcp}!I2:I,${rcp}!L2:L,"Active",${rcp}!G2:G,"<>Cash Box")+SUMIFS(${cap}!F2:F,${cap}!H2:H,"Active",${cap}!D2:D,"Capital Introduced",${cap}!E2:E,"<>Cash Box")+SUMIFS(${cap}!F2:F,${cap}!H2:H,"Active",${cap}!D2:D,"Loan Received",${cap}!E2:E,"<>Cash Box")`],
      ['School Bank & UPI — Expenses + Salaries + Drawings + Loan Repay Out', `=SUMIFS(${exp}!I2:I,${exp}!M2:M,"Active",${exp}!G2:G,"School Bank")+SUMIFS(${exp}!I2:I,${exp}!M2:M,"Active",${exp}!G2:G,"School UPI")+SUMIFS(${sal}!I2:I,${sal}!L2:L,"Active",${sal}!J2:J,"<>Cash Box")+SUMIFS(${cap}!F2:F,${cap}!H2:H,"Active",${cap}!D2:D,"<>Capital Introduced",${cap}!D2:D,"<>Loan Received",${cap}!E2:E,"<>Cash Box")`],
      ['EXACT SCHOOL BANK / UPI BALANCE', `=B16-B17`],
      ['', ''],
      ['FOUNDER / PARTNER & LOAN STANDING', 'Amount (INR)'],
      ['Total Capital Introduced', `=SUMIFS(${cap}!F2:F,${cap}!H2:H,"Active",${cap}!D2:D,"Capital Introduced")`],
      ['Founder Personal Expenses Paid', `=SUMIFS(${exp}!I2:I,${exp}!M2:M,"Active",${exp}!G2:G,"Founder Personal")`],
      ['Reimbursements Settled to Founder', `=SUMIFS(${cap}!F2:F,${cap}!H2:H,"Active",${cap}!D2:D,"Reimbursement Paid")`],
      ['Pending Reimbursement Owed to Founder', `=B22-B23`],
      ['Project Loans Received', `=SUMIFS(${cap}!F2:F,${cap}!H2:H,"Active",${cap}!D2:D,"Loan Received")`],
      ['Project Loans Repaid (Principal)', `=SUMIFS(${cap}!F2:F,${cap}!H2:H,"Active",${cap}!D2:D,"Loan Repayment")`],
      ['Outstanding Project Loan Balance', `=B25-B26`]
    ];
    sum.getRange(1, 1, rows.length, 2).setValues(rows);
    sum.getRange(1, 1, 1, 2).setBackground('#0D2B6B').setFontColor('#FFFFFF').setFontWeight('bold');
    sum.getRange(6, 1, 1, 2).setBackground('#F97316').setFontColor('#FFFFFF').setFontWeight('bold');
    sum.getRange(12, 1, 1, 2).setBackground('#16A34A').setFontColor('#FFFFFF').setFontWeight('bold');
    sum.getRange(20, 1, 1, 2).setBackground('#7C3AED').setFontColor('#FFFFFF').setFontWeight('bold');
    sum.getRange(15, 1, 1, 2).setBackground('#DCFCE7').setFontWeight('bold');
    sum.getRange(18, 1, 1, 2).setBackground('#E0F2FE').setFontWeight('bold');
    sum.getRange(24, 1, 1, 2).setBackground('#FEF9C3').setFontWeight('bold');
    sum.getRange(2, 2, rows.length - 1, 1).setNumberFormat('#,##0');
    sum.setColumnWidth(1, 380);
    sum.setColumnWidth(2, 160);
  }
  return sum;
}

function ensureAdmSummarySheet_(ss) {
  let summary = ss.getSheetByName(FIN_CONFIG.ADM_SUMMARY_SHEET);
  if (!summary) summary = ss.insertSheet(FIN_CONFIG.ADM_SUMMARY_SHEET);
  if (summary.getLastRow() === 0) {
    const d = FIN_CONFIG.ADMISSIONS_SHEET;
    const rows = [
      ['Hugs and Giggles — Admissions 2027-28 Summary', ''],
      ['Total Parent Enquiries', `=COUNTA(${d}!A2:A)`],
      ['Early-Bird Rs.2,000 OFF Discussed', `=COUNTIF(${d}!R2:R, "Yes*")`],
      ['Admission Confirmed', `=COUNTIF(${d}!U2:U, "Admission Confirmed")`]
    ];
    summary.getRange(1, 1, rows.length, 2).setValues(rows);
    summary.getRange(1, 1, 1, 2).setBackground('#0D2B6B').setFontColor('#FFFFFF').setFontWeight('bold');
    summary.setColumnWidth(1, 300);
    summary.setColumnWidth(2, 120);
  }
  return summary;
}

function ensureChecklistSheet_(ss) {
  let check = ss.getSheetByName(FIN_CONFIG.CHECKLIST_SHEET);
  if (!check) check = ss.insertSheet(FIN_CONFIG.CHECKLIST_SHEET);
  if (check.getLastRow() === 0) {
    check.appendRow(['Phase', 'Task', 'Owner', 'Status']);
    check.appendRow(['Phase 1', 'Deploy Unified Finance & Admissions Google Sheet', 'Harsha Lakhani', 'In Progress']);
    check.getRange(1, 1, 1, 4).setBackground('#0D2B6B').setFontColor('#FFFFFF').setFontWeight('bold');
  }
  return check;
}

/* ==================== HELPERS ==================== */
function ensureTableSheet_(ss, name, headers, headerColor) {
  let sheet = ss.getSheetByName(name);
  if (!sheet) sheet = ss.insertSheet(name);
  if (sheet.getLastRow() === 0) {
    sheet.appendRow(headers);
    sheet.getRange(1, 1, 1, headers.length)
      .setBackground(headerColor || '#0D2B6B')
      .setFontColor('#FFFFFF')
      .setFontWeight('bold')
      .setWrap(true);
    sheet.setFrozenRows(1);
    sheet.setColumnWidths(1, headers.length, 140);
  }
  return sheet;
}

function findRow_(sheet, syncCol, syncKey, idCol, idVal) {
  const lastRow = sheet.getLastRow();
  if (lastRow <= 1) return -1;
  const numRows = lastRow - 1;
  if (syncKey) {
    const syncVals = sheet.getRange(2, syncCol, numRows, 1).getValues();
    for (let i = 0; i < numRows; i++) {
      if (String(syncVals[i][0]).trim() === syncKey) return i + 2;
    }
    return -1;
  }
  if (idVal) {
    const cleanId = String(idVal).trim();
    const idVals = sheet.getRange(2, idCol, numRows, 1).getValues();
    for (let i = 0; i < numRows; i++) {
      if (String(idVals[i][0]).trim() === cleanId) return i + 2;
    }
  }
  return -1;
}

function upsertRow_(sheet, rowIdx, rowValues, preserveCol) {
  if (rowIdx > 1) {
    if (preserveCol > 0) {
      const orig = sheet.getRange(rowIdx, preserveCol).getValue();
      if (orig) rowValues[preserveCol - 1] = String(orig);
    }
    sheet.getRange(rowIdx, 1, 1, rowValues.length).setValues([rowValues]);
  } else {
    // Prevent voucher/ID collision when two devices insert offline simultaneously
    const curId = String(rowValues[0] || '').trim();
    const lastRow = sheet.getLastRow();
    if (curId && lastRow > 1) {
      const existingIds = sheet.getRange(2, 1, lastRow - 1, 1).getValues().map(r => String(r[0] || '').trim());
      if (existingIds.indexOf(curId) !== -1) {
        const m = curId.match(/^(.*?)(\d+)$/);
        if (m) {
          const pfx = m[1], width = m[2].length;
          let maxN = 0;
          existingIds.forEach(eid => {
            const em = eid.match(/(\d+)$/);
            if (em && eid.indexOf(pfx) === 0) maxN = Math.max(maxN, parseInt(em[1], 10));
          });
          rowValues[0] = pfx + String(maxN + 1).padStart(width, '0');
        }
      }
    }
    sheet.appendRow(rowValues);
  }
}

function formatSheetDate_(val) {
  if (!val) return '';
  if (Object.prototype.toString.call(val) === '[object Date]' && !isNaN(val.getTime())) {
    return Utilities.formatDate(val, Session.getScriptTimeZone() || 'Asia/Kolkata', 'yyyy-MM-dd');
  }
  return String(val);
}

function nowFormatted_() {
  return Utilities.formatDate(new Date(), Session.getScriptTimeZone() || 'Asia/Kolkata', 'dd MMM yyyy, hh:mm a');
}

function todayIso_() {
  return Utilities.formatDate(new Date(), Session.getScriptTimeZone() || 'Asia/Kolkata', 'yyyy-MM-dd');
}

function num_(v) {
  const n = Number(v);
  return isNaN(n) ? 0 : n;
}

function cleanPhone_(p) {
  const d = String(p || '').replace(/\D/g, '');
  return d.length >= 10 ? d.slice(-10) : d;
}

function sendSafeEmail_(subject, body) {
  try { MailApp.sendEmail(FIN_CONFIG.SCHOOL_EMAIL, subject, body); } catch (e) {}
}

function jsonOut_(obj) {
  return ContentService
    .createTextOutput(JSON.stringify(obj))
    .setMimeType(ContentService.MimeType.JSON);
}
