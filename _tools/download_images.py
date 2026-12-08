import os, re, urllib.request, urllib.parse, time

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
    if not filename:
        filename = f"img_{i}"
    local_path = os.path.join("assets", filename)
    
    if os.path.exists(local_path) and os.path.getsize(local_path) > 0:
        success += 1
        continue

    # ✅ ساخت درست آدرس Wayback برای دامنه اصلی
    if url.startswith("//"):
        original = "https:" + url
    elif url.startswith("/"):
        original = "http://virus32.blog.ir" + url
    else:
        original = url

    # لینک Wayback برای دریافت از آرشیو
    wayback_url = f"https://web.archive.org/web/2020id_/{original}"
    
    try:
        req = urllib.request.Request(wayback_url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = resp.read()
            if len(data) > 0:
                with open(local_path, "wb") as out:
                    out.write(data)
                print(f"[{i}/{len(urls)}] [OK] {filename} ({len(data)}b)")
                success += 1
            else:
                print(f"[{i}/{len(urls)}] [EMPTY] {filename}")
                failed += 1
                failed_list.append(original)
    except Exception as e:
        print(f"[{i}/{len(urls)}] [FAIL] {filename} -> {e}")
        failed += 1
        failed_list.append(original)

    time.sleep(0.3)

print(f"\nDone! Success: {success}, Failed: {failed}")
if failed_list:
    with open("failed_images.txt", "w") as f:
        f.write("\n".join(failed_list))
    print("Failed list saved to failed_images.txt")
