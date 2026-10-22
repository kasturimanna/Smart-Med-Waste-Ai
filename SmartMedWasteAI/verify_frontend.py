import re

with open('index.html', 'r', encoding='utf-8') as f:
    html = f.read()

with open('script.js', 'r', encoding='utf-8') as f:
    js = f.read()

ids = set(re.findall(r'getElementById\([\'"]([\w\-]+)[\'"]\)', js))
missing = [i for i in sorted(ids) if f'id="{i}"' not in html and f"id='{i}'" not in html]
print(f"Total getElementById queries: {len(ids)}")
print(f"Missing IDs in index.html ({len(missing)}): {missing}")
