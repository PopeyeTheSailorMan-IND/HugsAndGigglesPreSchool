/**
 * Hugs and Giggles — Social Media Captions Google Sheet Backend
 * Account: hugsandgigglesahmd@gmail.com
 *
 * Creates & maintains a clean, mobile-friendly "Social_Media_Captions" tab
 * so the Founder (Harsha Lakhani) can open Google Sheets on her phone,
 * tap any caption, copy, and paste straight into Instagram / Facebook / WhatsApp!
 *
 * Setup: See FOUNDER_GOOGLE_SHEET_SETUP.md (takes ~3 minutes, ₹0/month).
 */

var SHEET_NAME = "Social_Media_Captions";

var HEADERS = [
  "Post_ID",
  "Title",
  "Category",
  "Status",
  "Best_Post_Timing",
  "Location_Tag",
  "IG_FB_Caption_With_Hashtags",
  "WhatsApp_Status_Caption",
  "IG_Alt_Text",
  "Target_SEO_Keywords",
  "IG_Poster_File",
  "Status_Poster_File",
  "Posting_Tip",
  "Last_Updated"
];

/**
 * Run this once manually from Apps Script Editor (optional — auto-runs on first sync too).
 */
function setupSocialSheet() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sheet = ss.getSheetByName(SHEET_NAME);
  if (!sheet) {
    sheet = ss.insertSheet(SHEET_NAME);
  }

  sheet.getRange(1, 1, 1, HEADERS.length).setValues([HEADERS]);
  var headerRange = sheet.getRange(1, 1, 1, HEADERS.length);
  headerRange
    .setBackground("#0D2B6B")
    .setFontColor("#FFFFFF")
    .setFontWeight("bold")
    .setFontFamily("Inter")
    .setFontSize(10)
    .setVerticalAlignment("middle")
    .setWrap(true);
  sheet.setRowHeight(1, 36);
  sheet.setFrozenRows(1);
  sheet.setFrozenColumns(2);

  // Mobile-friendly column widths
  var widths = [100, 210, 140, 130, 190, 180, 380, 280, 280, 240, 220, 220, 260, 110];
  widths.forEach(function (w, i) {
    sheet.setColumnWidth(i + 1, w);
  });

  // Status dropdown validation
  var statusRule = SpreadsheetApp.newDataValidation()
    .requireValueInList(["Ready to Post", "Sent to Founder", "Posted"], true)
    .setAllowInvalid(false)
    .build();
  sheet.getRange(2, 4, 200, 1).setDataValidation(statusRule);

  // Wrap text across data area for easy reading on phone
  sheet.getRange(2, 1, 200, HEADERS.length)
    .setVerticalAlignment("top")
    .setWrap(true)
    .setFontSize(10);

  return sheet;
}

/**
 * Receives 1-click sync POST requests from Social_Media_Library.html
 */
function doPost(e) {
  try {
    var payload = JSON.parse(e.postData.contents || "{}");
    if (payload.action !== "sync_all" || !Array.isArray(payload.posts)) {
      return jsonResponse({ ok: false, error: "Invalid payload" });
    }

    var lock = LockService.getScriptLock();
    lock.waitLock(10000);

    try {
      var sheet = setupSocialSheet();

      // Preserve any Status updates the founder already changed on her phone!
      var existingStatuses = {};
      var lastRow = sheet.getLastRow();
      if (lastRow >= 2) {
        var existing = sheet.getRange(2, 1, lastRow - 1, 4).getValues();
        existing.forEach(function (row) {
          if (row[0] && row[3]) {
            existingStatuses[String(row[0])] = String(row[3]);
          }
        });
      }

      // Build rows (merge preserving "Posted" if founder marked it Posted on phone)
      var rows = payload.posts.map(function (p) {
        var id = String(p.Post_ID || "");
        var finalStatus = p.Status || "Ready to Post";
        if (existingStatuses[id] === "Posted") {
          finalStatus = "Posted";
        }
        return HEADERS.map(function (h) {
          if (h === "Status") return finalStatus;
          return p[h] !== undefined ? String(p[h]) : "";
        });
      });

      // Clear old data rows & write fresh sorted rows
      if (lastRow >= 2) {
        sheet.getRange(2, 1, lastRow - 1, HEADERS.length).clearContent();
      }
      if (rows.length > 0) {
        sheet.getRange(2, 1, rows.length, HEADERS.length).setValues(rows);
      }

      // Color-code Status column
      for (var r = 0; r < rows.length; r++) {
        var cell = sheet.getRange(r + 2, 4);
        var st = rows[r][3];
        if (st === "Posted") {
          cell.setBackground("#DCFCE7").setFontColor("#166534").setFontWeight("bold");
        } else if (st === "Sent to Founder") {
          cell.setBackground("#E0F2FE").setFontColor("#075985").setFontWeight("bold");
        } else {
          cell.setBackground("#FFEDD5").setFontColor("#9A3412").setFontWeight("bold");
        }
      }

      return jsonResponse({ ok: true, count: rows.length, updatedAt: new Date().toISOString() });
    } finally {
      lock.releaseLock();
    }
  } catch (err) {
    return jsonResponse({ ok: false, error: err.message });
  }
}

/**
 * Quick health check if opened in browser
 */
function doGet() {
  return jsonResponse({
    ok: true,
    service: "Hugs and Giggles Social Media Captions Sheet Sync",
    sheet: SHEET_NAME
  });
}

function jsonResponse(obj) {
  return ContentService
    .createTextOutput(JSON.stringify(obj))
    .setMimeType(ContentService.MimeType.JSON);
}
