import json
import sys
from docling.document_converter import DocumentConverter

def main():
    print("Starting Docling PDF conversion...")
    converter = DocumentConverter()
    result = converter.convert("document.pdf")
    
    # Check page count
    pages = result.document.pages
    page_count = len(pages)
    print(f"Detected page count: {page_count}")
    
    # Export markdown with page numbers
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

    extracted_text = "\n".join(extracted_md_lines)
    with open("extracted.md", "w", encoding="utf-8") as f:
        f.write(extracted_text)
    print("extracted.md generated successfully.")
        
    # Source sentences and terms to verify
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
    
    errors = []
    
    # 1. Page count check
    if page_count != 2:
        errors.append(f"Page count mismatch: expected 2, got {page_count}")
        
    # 2. Missing text check
    for item in source_items:
        if item not in extracted_text:
            errors.append(f"Missing text in extraction: '{item}'")
            
    comparison = {
        "page_count": page_count,
        "expected_page_count": 2,
        "errors": errors,
        "extracted_preview": extracted_text[:1000]
    }
    
    with open("comparison.json", "w", encoding="utf-8") as f:
        json.dump(comparison, f, ensure_ascii=False, indent=2)
    print("comparison.json generated successfully.")
        
    if errors:
        print("Verification failed with errors:")
        for err in errors:
            print(f" - {err}")
        sys.exit(1)
    else:
        print("Verification passed successfully! All checks met.")

if __name__ == "__main__":
    main()
