from docx import Document
import json
import os

def convert_docx_to_json(docx_path, json_path):
    doc = Document(docx_path)
    questions = [p.text.strip() for p in doc.paragraphs if p.text.strip()]

    os.makedirs(os.path.dirname(json_path), exist_ok=True)
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(questions, f, indent=2)

    print(f"✅ Extracted {len(questions)} questions to {json_path}")

if __name__ == "__main__":
    convert_docx_to_json("data/report 2.docx", "data/questions.json")

