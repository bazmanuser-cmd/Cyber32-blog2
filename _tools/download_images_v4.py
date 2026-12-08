import os, re, urllib.request, urllib.parse, time, json

os.makedirs("assets", exist_ok=True)

pattern = re.compile(r'(?:src|href)="([^"]*\.(?:jpg|jpeg|png|gif|webp|svg|bmp))[^"]*"', re.IGNORECASE)
urls = set()

for root, dirs, files in os.walk("."):
    for f in files:
        if f.endswith(".html"):
            path = os.path.join(root, f)
            try:
                with open(path, "r", encoding="utf-8", errors="ignore") as fh:
                    content = fh.read()
                for m in pattern.finditer(content):
                    urls.add(m.group(1))
            except:
                pass

print(f"Found {len(urls)} unique image URLs")

success = 0
failed = 0
failed_list = []

for i, url in enumerate(sorted(urls), 1):
    parsed = urllib.parse.urlparse(url)
    filename = os.path.basename(parsed.path)
    if not filename or len(filename) > 100:
        filename = f"img_{i}"
    filename = re.sub(r'[^\w\.\-]', '_', filename)
    local_path = os.path.join("assets", filename)
    
    if os.path.exists(local_path) and os.path.getsize(local_path) > 0:
        success += 1
        continue

    if url.startswith("//"):
        original = "https:" + url
    elif url.startswith("/"):
        original = "http://virus32.blog.ir" + url
    else:
        original = url

    # حذف فیلتر statuscode و گرفتن همه نسخه‌ها
    cdx_url = f"https://web.archive.org/cdx/search/cdx?url={urllib.parse.quote(original, safe='')}&output=json&limit=5"
    
    archived_url = None
    try:
        req = urllib.request.Request(cdx_url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode())
            
        if len(data) > 1:
            # آخرین نسخه را انتخاب کن
            row = data[-1]
            timestamp = row[1]
            original_captured = row[2]
            status = row[4] if len(row) > 4 else "?"
            archived_url = f"https://web.archive.org/web/{timestamp}id_/{original_captured}"
            print(f"[{i}/{len(urls)}] [FOUND status={status}] {filename}")
        else:
            # اگر دقیق پیدا نشد، با پیشوند دامنه جستجو کن
            domain_search = f"bayanbox.ir"
            print(f"[{i}/{len(urls)}] [NO-EXACT] {filename}")
    except Exception as e:
        print(f"[{i}/{len(urls)}] [CDX-ERR] {filename} -> {e}")

    if archived_url:
        try:
            req2 = urllib.request.Request(archived_url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req2, timeout=30) as resp2:
                img_data = resp2.read()
                if len(img_data) > 0:
                    with open(local_path, "wb") as out:
                        out.write(img_data)
                    print(f"         -> [OK] saved ({len(img_data)}b)")
                    success += 1
                else:
                    failed += 1
                    failed_list.append(original)
        except Exception as e:
            print(f"         -> [DL-FAIL] {e}")
            failed += 1
            failed_list.append(original)
    else:
        failed += 1
        failed_list.append(original)

    time.sleep(1)

print(f"\nDone! Success: {success}, Failed: {failed}")
if failed_list:
    with open("failed_images.txt", "w") as f:
        f.write("\n".join(failed_list))
