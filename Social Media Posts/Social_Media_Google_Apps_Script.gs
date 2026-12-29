/**
 * Hugs and Giggles — Social Media Captions + 30-Day Calendar + Daily Auto-Reminder
 * Account: hugsandgigglesahmd@gmail.com
 * Cost: ₹0/month (Runs on Google Servers even when your PC is OFF!)
 *
 * Features:
 *  1. Tab "Social_Media_Captions"  — Mobile-friendly copy-paste captions & hashtags
 *  2. Tab "30_Day_Calendar"        — 4–5 posts/week schedule + Saves/Shares/Leads tracking
 *  3. Daily 8:30 AM IST Reminder   — Automatic Email (+ optional Telegram Bot!) to Founder
 *
 * After updating this code in Apps Script:
 *  - Click Deploy -> Manage deployments -> Edit (pencil) -> New version -> Deploy
 *    (Keeps your exact same Web App URL!)
 *  - Run "installDailyReminderTrigger" ONCE from the dropdown to turn on 8:30 AM emails!
 *  - Optional Telegram: Project Settings -> Script Properties -> add TELEGRAM_BOT_TOKEN & TELEGRAM_CHAT_ID
 *  - Optional extra Founder Email: Script Properties -> add FOUNDER_EMAIL (comma-separated allowed)
 */

var SHEET_NAME = "Social_Media_Captions";
var CALENDAR_SHEET_NAME = "30_Day_Calendar";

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

var CAL_HEADERS = [
  "Date_ISO",
  "Display_Date",
  "Day",
  "Post_Time",
  "Pillar",
  "Post_ID",
  "Format",
  "Topic",
  "Channels",
  "Status",
  "Saves",
  "Shares",
  "WhatsApp_Leads",
  "Notes"
];

function setupSocialSheet() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sheet = ss.getSheetByName(SHEET_NAME);
  if (!sheet) sheet = ss.insertSheet(SHEET_NAME);

  sheet.getRange(1, 1, 1, HEADERS.length).setValues([HEADERS]);
  sheet.getRange(1, 1, 1, HEADERS.length)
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

  var widths = [100, 210, 140, 140, 190, 180, 380, 280, 280, 240, 220, 220, 260, 110];
  widths.forEach(function (w, i) { sheet.setColumnWidth(i + 1, w); });

  var statusRule = SpreadsheetApp.newDataValidation()
    .requireValueInList(["Ready to Post", "Need Shoot", "Scheduled in Meta", "Sent to Founder", "Posted"], true)
    .setAllowInvalid(false)
    .build();
  sheet.getRange(2, 4, 200, 1).setDataValidation(statusRule);
  sheet.getRange(2, 1, 200, HEADERS.length).setVerticalAlignment("top").setWrap(true).setFontSize(10);
  return sheet;
}

function setupCalendarSheet() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sheet = ss.getSheetByName(CALENDAR_SHEET_NAME);
  if (!sheet) sheet = ss.insertSheet(CALENDAR_SHEET_NAME);

  sheet.getRange(1, 1, 1, CAL_HEADERS.length).setValues([CAL_HEADERS]);
  sheet.getRange(1, 1, 1, CAL_HEADERS.length)
    .setBackground("#F97316")
    .setFontColor("#FFFFFF")
    .setFontWeight("bold")
    .setFontFamily("Inter")
    .setFontSize(10)
    .setVerticalAlignment("middle")
    .setWrap(true);
  sheet.setRowHeight(1, 36);
  sheet.setFrozenRows(1);
  sheet.setFrozenColumns(2);

  var widths = [105, 95, 65, 95, 100, 95, 110, 280, 120, 140, 70, 70, 110, 240];
  widths.forEach(function (w, i) { sheet.setColumnWidth(i + 1, w); });

  var statusRule = SpreadsheetApp.newDataValidation()
    .requireValueInList(["Ready to Post", "Need Shoot", "Quick Photo", "Scheduled in Meta", "Posted"], true)
    .setAllowInvalid(false)
    .build();
  sheet.getRange(2, 10, 200, 1).setDataValidation(statusRule);
  sheet.getRange(2, 1, 200, CAL_HEADERS.length).setVerticalAlignment("top").setWrap(true).setFontSize(10);
  return sheet;
}

function styleStatusCell(cell, st) {
  if (st === "Posted") {
    cell.setBackground("#DCFCE7").setFontColor("#166534").setFontWeight("bold");
  } else if (st === "Scheduled in Meta" || st === "Sent to Founder") {
    cell.setBackground("#E0F2FE").setFontColor("#075985").setFontWeight("bold");
  } else if (st === "Need Shoot" || st === "Quick Photo") {
    cell.setBackground("#FEF9C3").setFontColor("#854D0E").setFontWeight("bold");
  } else {
    cell.setBackground("#FFEDD5").setFontColor("#9A3412").setFontWeight("bold");
  }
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
      // 1. Sync Social_Media_Captions
      var sheet = setupSocialSheet();
      var existingStatuses = {};
      var lastRow = sheet.getLastRow();
      if (lastRow >= 2) {
        var existing = sheet.getRange(2, 1, lastRow - 1, 4).getValues();
        existing.forEach(function (row) {
          if (row[0] && row[3]) existingStatuses[String(row[0])] = String(row[3]);
        });
      }

      var rows = payload.posts.map(function (p) {
        var id = String(p.Post_ID || "");
        var finalStatus = p.Status || "Ready to Post";
        if (existingStatuses[id] === "Posted" || existingStatuses[id] === "Scheduled in Meta") {
          finalStatus = existingStatuses[id];
        }
        return HEADERS.map(function (h) {
          if (h === "Status") return finalStatus;
          return p[h] !== undefined ? String(p[h]) : "";
        });
      });

      if (lastRow >= 2) sheet.getRange(2, 1, lastRow - 1, HEADERS.length).clearContent();
      if (rows.length > 0) {
        sheet.getRange(2, 1, rows.length, HEADERS.length).setValues(rows);
        for (var r = 0; r < rows.length; r++) {
          styleStatusCell(sheet.getRange(r + 2, 4), rows[r][3]);
        }
      }

      // 2. Sync 30_Day_Calendar (preserving founder's Status / Saves / Shares / Leads!)
      var calCount = 0;
      if (Array.isArray(payload.calendar) && payload.calendar.length > 0) {
        var calSheet = setupCalendarSheet();
        var calExisting = {};
        var calLast = calSheet.getLastRow();
        if (calLast >= 2) {
          var prev = calSheet.getRange(2, 1, calLast - 1, CAL_HEADERS.length).getValues();
          prev.forEach(function (row) {
            var key = String(row[0]) + "|" + String(row[5]);
            calExisting[key] = { status: row[9], saves: row[10], shares: row[11], leads: row[12] };
          });
        }

        var calRows = payload.calendar.map(function (c) {
          var key = String(c.Date_ISO || "") + "|" + String(c.Post_ID || "");
          var ex = calExisting[key] || {};
          var st = c.Status || "Ready to Post";
          if (ex.status === "Posted" || ex.status === "Scheduled in Meta") st = ex.status;
          return [
            String(c.Date_ISO || ""),
            String(c.Display_Date || ""),
            String(c.Day || ""),
            String(c.Post_Time || ""),
            String(c.Pillar || ""),
            String(c.Post_ID || ""),
            String(c.Format || ""),
            String(c.Topic || ""),
            String(c.Channels || ""),
            st,
            ex.saves !== undefined ? ex.saves : "",
            ex.shares !== undefined ? ex.shares : "",
            ex.leads !== undefined ? ex.leads : "",
            String(c.Notes || "")
          ];
        });

        if (calLast >= 2) calSheet.getRange(2, 1, calLast - 1, CAL_HEADERS.length).clearContent();
        calSheet.getRange(2, 1, calRows.length, CAL_HEADERS.length).setValues(calRows);
        for (var cr = 0; cr < calRows.length; cr++) {
          styleStatusCell(calSheet.getRange(cr + 2, 10), calRows[cr][9]);
        }
        calCount = calRows.length;
      }

      return jsonResponse({
        ok: true,
        count: rows.length,
        calendarCount: calCount,
        updatedAt: new Date().toISOString()
      });
    } finally {
      lock.releaseLock();
    }
  } catch (err) {
    return jsonResponse({ ok: false, error: err.message });
  }
}

/**
 * Run this ONCE manually from the Apps Script dropdown to enable automatic
 * 8:30 AM IST daily reminders for Harsha ma'am!
 */
function installDailyReminderTrigger() {
  // Remove any duplicate triggers first
  ScriptApp.getProjectTriggers().forEach(function (t) {
    if (t.getHandlerFunction() === "sendDailyFounderReminder") {
      ScriptApp.deleteTrigger(t);
    }
  });
  ScriptApp.newTrigger("sendDailyFounderReminder")
    .timeBased()
    .everyDays(1)
    .atHour(8)
    .nearMinute(30)
    .inTimezone("Asia/Kolkata")
    .create();
  Logger.log("✅ Daily 8:30 AM IST Founder Reminder Trigger Installed!");
}

/**
 * Sends a morning summary email (and optional Telegram message!) for TODAY's post.
 * You can also click "Run -> sendDailyFounderReminder" anytime to test it!
 */
function sendDailyFounderReminder() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var calSheet = ss.getSheetByName(CALENDAR_SHEET_NAME);
  var capSheet = ss.getSheetByName(SHEET_NAME);
  if (!calSheet || !capSheet) return;

  var todayIso = Utilities.formatDate(new Date(), "Asia/Kolkata", "yyyy-MM-dd");
  var dayName = Utilities.formatDate(new Date(), "Asia/Kolkata", "EEEE");
  var calData = calSheet.getDataRange().getValues();
  var capData = capSheet.getDataRange().getValues();

  // Map Post_ID -> caption row
  var capMap = {};
  for (var i = 1; i < capData.length; i++) {
    if (capData[i][0]) capMap[String(capData[i][0])] = capData[i];
  }

  // Find today's calendar items
  var todays = [];
  for (var j = 1; j < calData.length; j++) {
    var rowDate = calData[j][0];
    var iso = rowDate instanceof Date
      ? Utilities.formatDate(rowDate, "Asia/Kolkata", "yyyy-MM-dd")
      : String(rowDate).trim();
    if (iso === todayIso) todays.push(calData[j]);
  }

  // Extra weekly nudges (Sunday batch + Friday GBP)
  var weeklyNudge = "";
  if (dayName === "Sunday") {
    weeklyNudge = "📌 <strong>Sunday Batch Day (20 min):</strong> Open Meta Business Suite and queue next week's 4–5 Instagram & Facebook posts!";
  } else if (dayName === "Friday") {
    weeklyNudge = "📍 <strong>Friday Google Maps Day (3 min):</strong> Upload 1 poster from this week to Google Business Profile (Add Update) to keep Kasindra Maps ranking high!";
  }

  if (todays.length === 0 && !weeklyNudge) return; // Nothing to nag on rest days!

  var props = PropertiesService.getScriptProperties();
  var emailTo = props.getProperty("FOUNDER_EMAIL") || "hugsandgigglesahmd@gmail.com";
  var subject = todays.length > 0
    ? "H&G Social Today (" + todays[0][1] + "): " + todays[0][7]
    : "H&G Social Weekly Nudge — " + dayName;

  var html = '<div style="font-family:Arial,sans-serif;max-width:600px;margin:auto;color:#0F172A;">'
    + '<div style="background:#0D2B6B;color:#fff;padding:16px 20px;border-radius:12px 12px 0 0;border-bottom:4px solid #F97316;">'
    + '<h2 style="margin:0;font-size:18px;">Hugs and Giggles — Daily Social Reminder</h2>'
    + '<p style="margin:4px 0 0;font-size:13px;color:#DBEAFE;">' + dayName + ' • ' + todayIso + ' • @hugsandgiggleskasindra</p></div>'
    + '<div style="background:#FFFFFF;border:1px solid #E2E8F0;padding:18px 20px;border-radius:0 0 12px 12px;">';

  var tgLines = ["📌 H&G Social Today (" + dayName + ", " + todayIso + ")"];

  todays.forEach(function (item) {
    var postId = String(item[5] || "");
    var cap = capMap[postId] || [];
    var waText = cap[7] || "";
    var igFile = cap[10] || "";
    var status = item[9] || "";

    html += '<div style="background:#FFF7ED;border:1.5px solid #FDBA74;border-radius:10px;padding:14px;margin-bottom:14px;">'
      + '<div style="font-size:12px;font-weight:bold;color:#EA580C;text-transform:uppercase;">' + item[4] + ' • ' + item[6] + ' • ' + item[3] + '</div>'
      + '<h3 style="margin:4px 0 8px;color:#0D2B6B;font-size:16px;">' + item[7] + '</h3>'
      + '<p style="margin:0 0 6px;font-size:13px;"><strong>Channels:</strong> ' + item[8] + ' &nbsp;|&nbsp; <strong>Status:</strong> ' + status + '</p>'
      + (igFile ? '<p style="margin:0 0 8px;font-size:13px;"><strong>Poster File:</strong> <code>' + igFile + '</code></p>' : '')
      + (waText ? '<div style="background:#F0FDF4;border:1px solid #86EFAC;padding:10px;border-radius:8px;font-size:13px;white-space:pre-wrap;"><strong>Copy for WhatsApp Status:</strong>\n' + waText + '</div>' : '')
      + '</div>';

    tgLines.push("\n• " + item[7] + " (" + item[6] + " @ " + item[3] + ")");
    tgLines.push("Channels: " + item[8] + " | Status: " + status);
    if (waText) tgLines.push("\nWhatsApp Status:\n" + waText);
  });

  if (weeklyNudge) {
    html += '<div style="background:#EFF6FF;border:1px solid #BFDBFE;padding:12px;border-radius:10px;font-size:13px;color:#0D2B6B;">' + weeklyNudge + '</div>';
    tgLines.push("\n" + weeklyNudge.replace(/<[^>]+>/g, ""));
  }

  html += '<p style="margin:14px 0 0;font-size:12px;color:#475569;">Open your Google Sheet: <a href="' + ss.getUrl() + '">H&amp;G Social Media Captions</a> • Sent automatically by Google Apps Script (₹0/mo).</p></div></div>';

  MailApp.sendEmail({
    to: emailTo,
    subject: subject,
    htmlBody: html
  });

  // Optional free Telegram Bot ping (if configured in Script Properties!)
  var botToken = props.getProperty("TELEGRAM_BOT_TOKEN");
  var chatId = props.getProperty("TELEGRAM_CHAT_ID");
  if (botToken && chatId) {
    sendTelegramText_(botToken, chatId, tgLines.join("\n"));
  }
}

/**
 * Safely sends plain text (with HTML escaping disabled by omitting parse_mode)
 * so underscores, hashtags, emojis & Gujarati text NEVER fail!
 */
function sendTelegramText_(botToken, chatId, text) {
  try {
    var resp = UrlFetchApp.fetch("https://api.telegram.org/bot" + botToken + "/sendMessage", {
      method: "post",
      contentType: "application/json",
      payload: JSON.stringify({
        chat_id: String(chatId).trim(),
        text: text,
        disable_web_page_preview: true
      }),
      muteHttpExceptions: true
    });
    Logger.log("Telegram status " + resp.getResponseCode() + ": " + resp.getContentText());
    return resp.getResponseCode() === 200;
  } catch (e) {
    Logger.log("Telegram error: " + e.message);
    return false;
  }
}

/**
 * Helper 1: After saving TELEGRAM_BOT_TOKEN in Script Properties and tapping
 * "Start" (or sending "Hi") to your bot on Founder's Telegram, run this ONCE
 * to automatically look up and save TELEGRAM_CHAT_ID!
 */
function findAndSaveTelegramChatId() {
  var props = PropertiesService.getScriptProperties();
  var botToken = (props.getProperty("TELEGRAM_BOT_TOKEN") || "").trim();
  if (!botToken) {
    Logger.log("❌ First add TELEGRAM_BOT_TOKEN in Project Settings -> Script Properties.");
    return;
  }
  var resp = UrlFetchApp.fetch("https://api.telegram.org/bot" + botToken + "/getUpdates", {
    muteHttpExceptions: true
  });
  var data = JSON.parse(resp.getContentText() || "{}");
  if (!data.ok || !Array.isArray(data.result) || data.result.length === 0) {
    Logger.log("❌ No messages found yet. On Founder's phone, open your bot in Telegram, tap START, send 'Hi', then run this again!");
    return;
  }
  var last = data.result[data.result.length - 1];
  var msg = last.message || last.edited_message || last.my_chat_member;
  var chat = msg && msg.chat ? msg.chat : null;
  if (!chat || !chat.id) {
    Logger.log("❌ Could not read chat ID. Full reply: " + resp.getContentText());
    return;
  }
  props.setProperty("TELEGRAM_CHAT_ID", String(chat.id));
  Logger.log("✅ Saved TELEGRAM_CHAT_ID = " + chat.id + " (" + (chat.first_name || chat.title || "Chat") + ")");
  sendTelegramText_(botToken, chat.id, "🎉 Hugs and Giggles Bot is CONNECTED!\n\nEvery morning at 8:30 AM, I will send today's social media post, WhatsApp Status caption, and Reel/GBP reminders right here. 💛");
}

/**
 * Helper 2: Click Run anytime to send a quick test ping to Founder's Telegram!
 */
function testTelegramPing() {
  var props = PropertiesService.getScriptProperties();
  var botToken = (props.getProperty("TELEGRAM_BOT_TOKEN") || "").trim();
  var chatId = (props.getProperty("TELEGRAM_CHAT_ID") || "").trim();
  if (!botToken || !chatId) {
    Logger.log("❌ Missing TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID in Script Properties.");
    return;
  }
  var ok = sendTelegramText_(
    botToken,
    chatId,
    "✅ Test Ping from Hugs and Giggles!\nDaily 8:30 AM Social Media reminders are ready to roll. 🚀"
  );
  Logger.log(ok ? "✅ Test message sent!" : "❌ Failed — check token/chat ID above.");
}

function doGet() {
  return jsonResponse({
    ok: true,
    service: "Hugs and Giggles Social Media Captions + 30-Day Calendar + Daily Reminder",
    sheets: [SHEET_NAME, CALENDAR_SHEET_NAME]
  });
}

function jsonResponse(obj) {
  return ContentService
    .createTextOutput(JSON.stringify(obj))
    .setMimeType(ContentService.MimeType.JSON);
}
