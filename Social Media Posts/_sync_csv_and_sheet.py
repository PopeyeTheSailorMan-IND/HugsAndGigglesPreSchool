import csv, json, pathlib, subprocess, urllib.request

base = pathlib.Path(__file__).resolve().parent
node_code = (
    "const fs = require('fs');"
    "const vm = require('vm');"
    "const src = fs.readFileSync(process.argv[1], 'utf8');"
    "const ctx = { window: {} };"
    "vm.runInNewContext(src, ctx);"
    "console.log(JSON.stringify({ posts: ctx.window.HG_SOCIAL_POSTS, cal: ctx.window.HG_30DAY_CALENDAR }));"
)
out = subprocess.check_output(
    ["node", "-e", node_code, str(base / "social_media_data.js")],
    text=True,
    encoding="utf-8",
)
data = json.loads(out)
posts = data["posts"]
cal = data["cal"]

headers = [
    "Post_ID", "Title", "Category", "Status", "Best_Post_Timing", "Location_Tag",
    "IG_FB_Caption_With_Hashtags", "WhatsApp_Status_Caption", "IG_Alt_Text",
    "Target_SEO_Keywords", "IG_Poster_File", "Status_Poster_File", "Posting_Tip", "Last_Updated"
]
rows = [{
    "Post_ID": p["id"],
    "Title": p["title"],
    "Category": p["category"],
    "Status": p["status"],
    "Best_Post_Timing": p["bestTiming"],
    "Location_Tag": p["locationTag"],
    "IG_FB_Caption_With_Hashtags": p["igCaption"],
    "WhatsApp_Status_Caption": p["waCaption"],
    "IG_Alt_Text": p["altText"],
    "Target_SEO_Keywords": p["keywords"],
    "IG_Poster_File": p["igImage"].split("/")[-1],
    "Status_Poster_File": p["statusImage"].split("/")[-1],
    "Posting_Tip": p["postingTip"],
    "Last_Updated": p["lastUpdated"],
} for p in posts]

cap_csv = base / "Social_Media_Captions_Sheet.csv"
with cap_csv.open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=headers)
    w.writeheader()
    w.writerows(rows)
print(f"Wrote {cap_csv.name}: {len(rows)} posts")

cal_headers = [
    "Date_ISO", "Display_Date", "Day", "Post_Time", "Pillar", "Post_ID",
    "Format", "Topic", "Channels", "Status", "Saves", "Shares", "WhatsApp_Leads", "Notes"
]
cal_rows = [{
    "Date_ISO": c["dateIso"],
    "Display_Date": c["displayDate"],
    "Day": c["day"],
    "Post_Time": c["time"],
    "Pillar": c["pillar"],
    "Post_ID": c["postId"],
    "Format": c["format"],
    "Topic": c["topic"],
    "Channels": c["channels"],
    "Status": c["status"],
    "Saves": "",
    "Shares": "",
    "WhatsApp_Leads": "",
    "Notes": c["notes"],
} for c in cal]

cal_csv = base / "30_Day_Calendar_Sheet.csv"
with cal_csv.open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cal_headers)
    w.writeheader()
    w.writerows(cal_rows)
print(f"Wrote {cal_csv.name}: {len(cal_rows)} rows")

url = "https://script.google.com/macros/s/AKfycbzoYfJyyhOcMHYL3yq4qsgEaihLdSN0Je4pVz8vKbpvxF9ARM9MFyh1IuzDT1mKCQ/exec"
payload = json.dumps({"action": "sync_all", "posts": rows, "calendar": cal_rows}).encode("utf-8")
req = urllib.request.Request(
    url, data=payload, headers={"Content-Type": "text/plain;charset=utf-8"}, method="POST"
)
with urllib.request.urlopen(req, timeout=30) as resp:
    print("Live Google Sheet sync:", resp.status, resp.read().decode("utf-8"))
