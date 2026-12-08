import os

# 1. ساخت فایل CSS سراسری برای فونت فارسی
os.makedirs("static/css", exist_ok=True)
css_content = """
@import url('https://fonts.googleapis.com/css2?family=Vazirmatn:wght@300;400;700&display=swap');
body, h1, h2, h3, h4, h5, h6, p, a, span, div, li, td, th, input, textarea {
    font-family: 'Vazirmatn', Tahoma, Arial, sans-serif !important;
}
"""
with open("static/css/font-fix.css", "w", encoding="utf-8") as f:
    f.write(css_content)

# 2. اصلاح انکودینگ و تزریق CSS به تمام فایل‌های HTML
fixed_encoding = 0
injected_css = 0

for root, dirs, files in os.walk("."):
    if ".git" in root or "node_modules" in root:
        continue
    for file in files:
        if file.endswith(".html"):
            filepath = os.path.join(root, file)
            
            # محاسبه مسیر نسبی به static/css/font-fix.css
            depth = root.count(os.sep)
            prefix = "../" * depth if depth > 0 else ""
            css_link = f'<link rel="stylesheet" href="{prefix}static/css/font-fix.css">'
            
            try:
                with open(filepath, "rb") as f:
                    raw = f.read()
                
                # تبدیل به UTF-8 اگر نیست
                try:
                    content = raw.decode('utf-8')
                except UnicodeDecodeError:
                    try:
                        content = raw.decode('windows-1256')
                        fixed_encoding += 1
                    except:
                        content = raw.decode('utf-8', errors='ignore')
                
                # تزریق CSS قبل از </head>
                if "font-fix.css" not in content:
                    if "</head>" in content:
                        content = content.replace("</head>", f"{css_link}\n</head>", 1)
                    elif "</HEAD>" in content:
                        content = content.replace("</HEAD>", f"{css_link}\n</HEAD>", 1)
                    else:
                        content = css_link + "\n" + content
                    injected_css += 1
                    
                with open(filepath, "w", encoding="utf-8") as f:
                    f.write(content)
            except Exception as e:
                pass

print(f"✅ Fixed encoding for {fixed_encoding} files.")
print(f"✅ Injected font CSS into {injected_css} HTML files.")
