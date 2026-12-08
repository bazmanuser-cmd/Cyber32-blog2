import os, re, urllib.parse

# 1. ساخت لیست تمام فایل‌های موجود در assets
assets_files = set()
if os.path.exists("assets"):
    assets_files = set(os.listdir("assets"))

# 2. الگوی پیدا کردن تگ‌های img
img_pattern = re.compile(r'<img[^>]+src="([^"]+)"[^>]*>', re.IGNORECASE)

removed_count = 0
hidden_count = 0

for root, dirs, files in os.walk("."):
    if ".git" in root or "node_modules" in root:
        continue
    for file in files:
        if file.endswith(".html"):
            filepath = os.path.join(root, file)
            with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()

            def replacer(match):
                global removed_count, hidden_count
                full_tag = match.group(0)
                src = match.group(1)
                
                # اگر لینک به assets اشاره دارد اما فایل وجود ندارد
                if "assets/" in src or src.startswith("../assets/"):
                    filename = os.path.basename(urllib.parse.urlparse(src).path)
                    if filename not in assets_files:
                        # به جای حذف کامل، با CSS مخفی‌اش می‌کنیم تا چیدمان به هم نریزد
                        hidden_count += 1
                        return full_tag.replace("<img", '<img style="display:none !important;"', 1)
                return full_tag

            new_content = img_pattern.sub(replacer, content)
            
            if new_content != content:
                with open(filepath, "w", encoding="utf-8") as f:
                    f.write(new_content)

print(f"✅ Hidden {hidden_count} broken image tags.")
