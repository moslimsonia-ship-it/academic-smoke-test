import json
import subprocess
import sys
from docling.document_converter import DocumentConverter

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

    docling_text = "\n".join(extracted_md_lines)
    with open("extracted.md", "w", encoding="utf-8") as f:
        f.write(docling_text)
    print("extracted.md generated.")

    print("Extracting with pdftotext -layout...")
    subprocess.run(["pdftotext", "-layout", "document.pdf", "extracted_pdftotext.txt"], check=True)
    with open("extracted_pdftotext.txt", "r", encoding="utf-8", errors="ignore") as f:
        pdftotext_text = f.read()

    source_items = [
        "Cours d'Introduction à l'Architecture x86 (La Pile)",
        "La gestion de la mémoire nécessite une attention particulière aux détails de la pile",
        "MOV AX, 0x1234",
        "PUSH AX",
        "Décrémente le SP de 2 octets",
        "SP = SP - 2",
        "Dépiler les Données (POP)",
        "Après avoir empilé des valeurs, il est possible de les récupérer",
        "POP BX",
        "Incrémente le SP de 2 octets",
        "SP = SP + 2"
    ]

    docling_results = {}
    pdftotext_results = {}
    errors = []

    if page_count != 2:
        errors.append(f"Page count mismatch: expected 2, got {page_count}")

    for item in source_items:
        in_docling = item in docling_text
        in_pdftotext = item in pdftotext_text
        
        docling_results[item] = in_docling
        pdftotext_results[item] = in_pdftotext
        
        if not in_docling:
            errors.append(f"Docling missing: '{item}'")
        if not in_pdftotext:
            errors.append(f"pdftotext missing: '{item}'")

    comparison = {
        "page_count": page_count,
        "docling_verification": docling_results,
        "pdftotext_verification": pdftotext_results,
        "errors": errors,
        "docling_preview": docling_text[:1000],
        "pdftotext_preview": pdftotext_text[:1000]
    }

    with open("comparison.json", "w", encoding="utf-8") as f:
        json.dump(comparison, f, ensure_ascii=False, indent=2)
    print("comparison.json generated.")

    if errors:
        print("Verification failed:")
        for err in errors:
            print(f" - {err}")
        sys.exit(1)
    else:
        print("Verification passed successfully!")

if __name__ == "__main__":
    main()
