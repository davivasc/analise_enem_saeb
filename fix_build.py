import sys

with open("build_notebook_real.py", "r") as f:
    content = f.read()

# Replace the inner safe_fn with a global one
old_safe_fn = """    # create safe filename
    def safe_fn(text):
        normalized = unicodedata.normalize('NFKD', text).encode('ASCII', 'ignore').decode('utf-8')
        return normalized.lower().replace(' ', '_').replace(':', '').replace('/', '_')"""

content = content.replace(old_safe_fn, "")

# Add it at the top level
add_global = """import warnings
import os
import unicodedata

def safe_fn(text):
    normalized = unicodedata.normalize('NFKD', text).encode('ASCII', 'ignore').decode('utf-8')
    return normalized.lower().replace(' ', '_').replace(':', '').replace('/', '_')
"""

content = content.replace("import warnings\nimport os\nimport unicodedata", add_global)

with open("build_notebook_real.py", "w") as f:
    f.write(content)
