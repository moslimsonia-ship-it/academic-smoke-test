import json
import re
import subprocess
import sys
import unicodedata
from docling.document_converter import DocumentConverter

def remove_tashkeel(text):
    tashkeel_pattern = re.compile(r'[\u064b-\u0652\u0670]')
    return tashkeel_pattern.sub('', text)

def normalize_text(text):
    normalized = unicodedata.normalize('NFKC', text)
    cleaned = remove_tashkeel(normalized)
    return cleaned

def main():
    print("Starting Docling PDF conversion...")
    converter = DocumentConverter()
    result = converter.convert("document.pdf")
    
    pages = result.document.pages
    page_count = len(pages)
    print(f"Detected page count: {page_count}")
    
    extracted_md_lines = []
    current_page = 1
    
    for item, level in result.document.iterate_items():
        page_no = item.prov[0].page_no if item.prov else 1
        if page_no != current_page:
            current_page = page_no
            extracted_md_lines.append(f"\n\n--- Page {current_page} ---\n\n")
        
        text = getattr(item, 'text', '')
        if text:
            extracted_md_lines.append(text)

    docling_extracted_text = "\n".join(extracted_md_lines)
    with open("extracted.md", "w", encoding="utf-8") as f:
        f.write(docling_extracted_text)
    print("extracted.md generated.")

    print("Extracting with pdftotext...")
    subprocess.run(["pdftotext", "-layout", "document.pdf", "extracted_pdftotext.txt"], check=True)
    with open("extracted_pdftotext.txt", "r", encoding="utf-8", errors="ignore") as f:
        pdftotext_text = f.read()

    source_items = [
        "الْمُكَدَّسُ",
        "La Pile",
        "المكدس هو بنية بيانات تعمل وفق مبدأ الداخل أخيرًا يخرج أولًا",
        "PUSH",
        "POP",
        "الإضافة إلى قمة المكدس",
        "الحذف من قمة المكدس",
        "مُؤشِّرُ الْمُكَدَّسِ",
        "Stack Pointer SP",
        "مؤشر المكدس يتتبع قمة الذاكرة ويتم تحديثه تلقائيا عند تنفيذ العمليات."
    ]

    raw_results = {}
    norm_results = {}
    errors = []

    if page_count != 2:
        errors.append(f"Page count mismatch: expected 2, got {page_count}")

    for item in source_items:
        raw_in_docling = item in docling_extracted_text
        raw_in_pdftotext = item in pdftotext_text
        
        norm_item = normalize_text(item)
        norm_docling = normalize_text(docling_extracted_text)
        norm_pdftotext = normalize_text(pdftotext_text)
        
        norm_in_docling = norm_item in norm_docling
        norm_in_pdftotext = norm_item in norm_pdftotext
        
        raw_results[item] = {
            "in_docling": raw_in_docling,
            "in_pdftotext": raw_in_pdftotext
        }
        norm_results[item] = {
            "in_docling": norm_in_docling,
            "in_pdftotext": norm_in_pdftotext
        }
        
        if not raw_in_docling:
            errors.append(f"Raw check failed in Docling for: '{item}'")

    comparison = {
        "page_count": page_count,
        "raw_comparison": raw_results,
        "normalized_comparison": norm_results,
        "errors": errors,
        "docling_preview": docling_extracted_text[:1000],
        "pdftotext_preview": pdftotext_text[:1000]
    }

    with open("comparison.json", "w", encoding="utf-8") as f:
        json.dump(comparison, f, ensure_ascii=False, indent=2)
    print("comparison.json generated.")

    if errors:
        print("Verification failed with strict checks:")
        for err in errors:
            print(f" - {err}")
        sys.exit(1)
    else:
        print("Verification passed successfully!")

if __name__ == "__main__":
    main()
