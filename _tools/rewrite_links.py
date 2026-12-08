import os, re, urllib.parse

# ساخت نقشه: نام فایل -> مسیر نسبی assets/...
# بر اساس اینکه فایل HTML در چه عمقی است
assets_files = set(os.listdir("assets")) if os.path.exists("assets") else set()

pattern = re.compile(r'((?:src|href)=")([^"]*\.(?:jpg|jpeg|png|gif|webp|svg|bmp))([^"]*")', re.IGNORECASE)

changed = 0
skipped = 0

for root, dirs, files in os.walk("."):
    # محاسبه مسیر نسبی به assets/ از این پوشه
    depth = root.count(os.sep) - 1  # منهای 1 برای "." 
    if depth < 0:
        depth = 0
    prefix = "../" * depth + "assets/" if depth > 0 else "assets/"
    
    for f in files:
        if not f.endswith(".html"):
            continue
        path = os.path.join(root, f)
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as fh:
                content = fh.read()
        except:
            continue
        
        def replacer(m):
            global changed, skipped
            before = m.group(1)
            url = m.group(2)
            after = m.group(3)
            
            # نام فایل
            name = os.path.basename(urllib.parse.urlparse(url).path)
            if not name:
                return m.group(0)
            
            # اگر در assets/ موجود است، لینک را عوض کن
            if name in assets_files:
                # اگر لینک از قبل نسبی است، دست نزن
                if url.startswith("assets/") or url.startswith("../"):
                    return m.group(0)
                changed += 1
                return before + prefix + name + after
            else:
                skipped += 1
                return m.group(0)
        
        new_content = pattern.sub(replacer, content)
        
        if new_content != content:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(new_content)

print(f"Changed: {changed} links")
print(f"Skipped (not in assets): {skipped} links")
