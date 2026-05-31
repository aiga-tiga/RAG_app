from pypdf import PdfReader
import json

def pdf_to_json(pdf_path):
    reader = PdfReader(pdf_path)

    data = []

    for i, page in enumerate(reader.pages):
        text = page.extract_text()

        if text:
            data.append({
                "page": i + 1,
                "text": text.strip()
            })

    return data


# 👇 make sure file name is correct here
pdf_path = "deep-work.pdf"

book_data = pdf_to_json(pdf_path)

with open("book.json", "w", encoding="utf-8") as f:
    json.dump(book_data, f, indent=2, ensure_ascii=False)

print("Saved PDF → book.json")