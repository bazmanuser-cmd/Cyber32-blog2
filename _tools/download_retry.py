import re
import os, urllib.request, urllib.parse, time, json

os.makedirs("assets", exist_ok=True)

# لیست فایل‌های مورد نظر
targets = [
    "001-vb-virus.bmp",
    "badcodcsh.png",
    "01-fac-ex.jpg",
    "jumper.jpg",
    "22222.png",
    "wink_smile.png",
    "Download.gif",
]

# پیدا کردن URL اصلی هر فایل از HTML
pattern = re.compile(r'(?:src|href)="([^"]*\.(?:jpg|jpeg|png|gif|webp|svg|bmp))[^"]*"', re.IGNORECASE)
url_map = {}

for root, dirs, files in os.walk("."):
    for f in files:
        if f.endswith(".html"):
            try:
                with open(os.path.join(root, f), "r", encoding="utf-8", errors="ignore") as fh:
                    content = fh.read()
                for m in pattern.finditer(content):
                    url = m.group(1)
                    name = os.path.basename(urllib.parse.urlparse(url).path)
                    if name in targets:
                        url_map.setdefault(name, url)
            except:
                pass

print(f"Found {len(url_map)} / {len(targets)} target URLs\n")

for name in targets:
    local_path = os.path.join("assets", name)
    if os.path.exists(local_path) and os.path.getsize(local_path) > 0:
        print(f"[SKIP] {name} (already exists)")
        continue

    if name not in url_map:
        print(f"[NO-URL] {name} (not found in HTML)")
        continue

    url = url_map[name]
    if url.startswith("//"):
        original = "https:" + url
    elif url.startswith("/"):
        original = "http://virus32.blog.ir" + url
    else:
        original = url

    cdx_url = f"https://web.archive.org/cdx/search/cdx?url={urllib.parse.quote(original, safe='')}&output=json&limit=5"
    
    archived_url = None
    try:
        req = urllib.request.Request(cdx_url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode())
        if len(data) > 1:
            row = data[-1]
            archived_url = f"https://web.archive.org/web/{row[1]}id_/{row[2]}"
            print(f"[FOUND] {name} -> status={row[4] if len(row)>4 else '?'}")
        else:
            print(f"[NO-ARCHIVE] {name}")
    except Exception as e:
        print(f"[CDX-ERR] {name} -> {e}")

    if archived_url:
        try:
            req2 = urllib.request.Request(archived_url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req2, timeout=60) as resp2:
                data = resp2.read()
                if len(data) > 0:
                    with open(local_path, "wb") as out:
                        out.write(data)
                    print(f"         -> [OK] saved ({len(data)}b)")
                else:
                    print(f"         -> [EMPTY]")
        except Exception as e:
            print(f"         -> [DL-FAIL] {e}")

    print(f"         waiting 4 seconds...\n")
    time.sleep(4)

print("Done.")
