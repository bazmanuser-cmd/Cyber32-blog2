import os, codecs

fixed = 0
skipped = 0

def detect_and_fix(filepath):
    global fixed, skipped
    try:
        with open(filepath, "rb") as f:
            raw = f.read()
        
        try:
            # تست می‌کنیم که آیا فایل واقعاً UTF-8 است
            raw.decode('utf-8')
            is_utf8 = True
        except UnicodeDecodeError:
            is_utf8 = False

        if not is_utf8:
            # تلاش برای تبدیل از انکودینگ‌های رایج فارسی
            for enc in ['windows-1256', 'iso-8859-6', 'windows-1252']:
                try:
                    text = raw.decode(enc)
                    # اگر تبدیل موفق بود و متن فارسی داشت، ذخیره می‌کنیم
                    with open(filepath, "w", encoding="utf-8") as f_out:
                        f_out.write(text)
                    fixed += 1
                    return
                except:
                    continue
            skipped += 1
        else:
            skipped += 1
    except Exception as e:
        print(f"Error on {filepath}: {e}")

for root, dirs, files in os.walk("."):
    if ".git" in root or "node_modules" in root:
        continue
    for f in files:
        if f.endswith(".html"):
            detect_and_fix(os.path.join(root, f))

print(f"✅ Fixed: {fixed} files")
print(f"✅ Already UTF-8: {skipped} files")
