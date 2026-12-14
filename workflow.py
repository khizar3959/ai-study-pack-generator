
import json
from io import BytesIO
from openai import OpenAI
from pypdf import PdfReader
from docx import Document

from prompts import STUDY_PACK_PROMPT


# ---------------- DOCUMENT EXTRACTION ----------------

def extract_document_text(uploaded_file):

    file_name = uploaded_file.name.lower()
    file_bytes = uploaded_file.getvalue()

    if file_name.endswith(".pdf"):

        reader = PdfReader(BytesIO(file_bytes))

        text = "\n".join(
            page.extract_text() or ""
            for page in reader.pages
        )

    elif file_name.endswith(".docx"):

        document = Document(BytesIO(file_bytes))

        text = "\n".join(
            paragraph.text
            for paragraph in document.paragraphs
        )

    elif file_name.endswith(".txt"):

        text = file_bytes.decode("utf-8", errors="replace")

    else:
        raise ValueError("Unsupported file format.")

    if not text.strip():
        raise ValueError(
            "No readable text found in the uploaded document."
        )

    return text[:25000]


# ---------------- AI GENERATION ----------------

def generate_study_pack(
    api_key,
    model,
    source_text,
    difficulty,
    flashcard_count,
    quiz_count,
    additional_instructions
):

    client = OpenAI(api_key=api_key)

    prompt = STUDY_PACK_PROMPT.format(
        difficulty=difficulty,
        flashcard_count=flashcard_count,
        quiz_count=quiz_count,
        additional_instructions=additional_instructions or "None"
    )

    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": prompt
            },
            {
                "role": "user",
                "content": (
                    "Create a study pack using this study material:\n\n"
                    + source_text
                )
            }
        ],
        response_format={"type": "json_object"},
        temperature=0.5
    )

    content = response.choices[0].message.content

    if not content:
        raise ValueError("AI returned an empty response.")

    result = json.loads(content)

    required_keys = [
        "overview",
        "summary",
        "key_concepts",
        "flashcards",
        "quiz",
        "revision_plan"
    ]

    for key in required_keys:
        if key not in result:
            raise ValueError(
                f"AI response is missing required section: {key}"
            )

    return result


# ---------------- MAIN WORKFLOW ----------------

def run_study_workflow(
    api_key,
    model,
    topic,
    uploaded_file,
    difficulty,
    flashcard_count,
    quiz_count,
    additional_instructions
):

    # STEP 1: Get source material

    if uploaded_file:

        source_text = extract_document_text(uploaded_file)

    else:

        source_text = (
            f"Study topic: {topic}\n"
            "Generate educational content about this topic."
        )

    # STEP 2: Generate study pack

    study_pack = generate_study_pack(
        api_key=api_key,
        model=model,
        source_text=source_text,
        difficulty=difficulty,
        flashcard_count=flashcard_count,
        quiz_count=quiz_count,
        additional_instructions=additional_instructions
    )

    # STEP 3: Return structured output

    return study_pack
