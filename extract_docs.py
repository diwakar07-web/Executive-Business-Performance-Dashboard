import os
import subprocess
import sys

try:
    import docx
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "python-docx"])
    import docx

def extract_docx(file_path, out_path):
    doc = docx.Document(file_path)
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join([p.text for p in doc.paragraphs]))

extract_docx('Product Requirements Document.docx', 'prd.txt')
extract_docx('Executive Business Performance Dashboard SRS.docx', 'srs.txt')
print("Extraction complete.")
