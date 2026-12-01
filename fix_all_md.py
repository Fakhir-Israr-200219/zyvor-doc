# fix_all_md.py
import os

def clean_file(filepath):
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()
    
    for char in ["\u200b", "\u200c", "\u200d", "\ufeff", "\u2060", "\u00a0"]:
        content = content.replace(char, "")
    
    replacements = {
        "вЂ‹": "", "вЂ“": "—", "вЂ”": "—",
        "вљ пёЏ": "⚠️", "вњ…": "✅", "вќЊ": "❌",
        "в†’": "→", "в†ђ": "←",
    }
    for old, new in replacements.items():
        content = content.replace(old, new)
    
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"✅ {filepath}")

# ✅ Script ke folder ke andar 'src' dhundo
script_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.join(script_dir, "src")

if not os.path.exists(src_dir):
    print(f"❌ Folder not found: {src_dir}")
    exit(1)

print(f"📁 Scanning: {src_dir}\n")

count = 0
for root, dirs, files in os.walk(src_dir):
    for file in files:
        if file.endswith(".md"):
            clean_file(os.path.join(root, file))
            count += 1

print(f"\n🎉 Cleaned {count} files")