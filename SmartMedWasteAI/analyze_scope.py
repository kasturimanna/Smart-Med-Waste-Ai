import re

with open('script.js', 'r', encoding='utf-8') as f:
    js = f.read()

# Find all function definitions at top level
fn_defs = set(re.findall(r'function\s+([a-zA-Z0-9_]+)\s*\(', js))
var_defs = set(re.findall(r'(?:let|const|var)\s+([a-zA-Z0-9_]+)\s*=', js))

print(f"Top-level / declared functions: {len(fn_defs)}")
print(f"Top-level / declared vars: {len(var_defs)}")

# Check where formatContainerDisplay is
for i, line in enumerate(js.splitlines()):
    if 'formatContainerDisplay' in line:
        print(f"Line {i+1}: {line}")
