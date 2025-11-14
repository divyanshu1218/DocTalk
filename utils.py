# utils.py - CLEAN WORKING VERSION (google-genai)

import os
from dotenv import load_dotenv
from google import genai
from PyPDF2 import PdfReader
import docx

# Load API key
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise RuntimeError("GEMINI_API_KEY is missing in .env")

# Create client
client = genai.Client(api_key=API_KEY)


def read_document(uploaded_file):
    name = uploaded_file.name.lower()

    if name.endswith(".pdf"):
        reader = PdfReader(uploaded_file)
        text = ""
        for page in reader.pages:
            txt = page.extract_text()
            if txt:
                text += txt + "\n"
        return text.strip()

    elif name.endswith(".docx"):
        doc = docx.Document(uploaded_file)
        return "\n".join(p.text for p in doc.paragraphs)

    elif name.endswith(".txt"):
        data = uploaded_file.read()
        if isinstance(data, bytes):
            return data.decode("utf-8", errors="ignore")
        return str(data)

    else:
        return ""


def get_answer_from_doc(uploaded_file, question):
    doc_text = read_document(uploaded_file)

    if not doc_text:
        return "Could not read the document. Unsupported file format."

    prompt = f"""
You are a helpful assistant. Read the following document and answer the question.

Document:
{doc_text}

Question: {question}

Answer:
"""

    # New google-genai API call
    response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=prompt
    )

    return response.text
