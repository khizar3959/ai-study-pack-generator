
import json
from io import BytesIO

from openai import OpenAI
from pypdf import PdfReader
from docx import Document

from prompts import STUDY_PACK_PROMPT


# ==========================================
# STEP 1: DOCUMENT TEXT EXTRACTION
# ==========================================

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

        text = file_bytes.decode(
            "utf-8",
            errors="replace"
        )

    else:
        raise ValueError("Unsupported file format.")

    if not text.strip():
        raise ValueError(
            "No readable text found in the uploaded document."
        )

    # Limit input size to avoid excessive token usage
    return text[:25000]


# ==========================================
# STEP 2: GENERATE STUDY PACK USING GROQ
# ==========================================

def generate_study_pack(
    api_key,
    model,
    source_text,
    difficulty,
    flashcard_count,
    quiz_count,
    additional_instructions
):

    # Groq API client (OpenAI-compatible)
    client = OpenAI(
        api_key=api_key,
        base_url="https://api.groq.com/openai/v1"
    )

    # Prepare AI instructions
    prompt = (
        STUDY_PACK_PROMPT
        .replace("{difficulty}", difficulty)
        .replace(
            "{flashcard_count}",
            str(flashcard_count)
        )
        .replace(
            "{quiz_count}",
            str(quiz_count)
        )
        .replace(
            "{additional_instructions}",
            additional_instructions or "None"
        )
    )

    # Call Groq API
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
                    "Create a study pack using the following "
                    "study material:\n\n"
                    + source_text
                )
            }
        ],

        response_format={
            "type": "json_object"
        },

        temperature=0.5,

        max_tokens=8000
    )

    # Extract AI response
    content = response.choices[0].message.content

    if not content:
        raise ValueError(
            "Groq returned an empty response."
        )

    # Convert JSON response into Python dictionary
    try:
        result = json.loads(content)

    except json.JSONDecodeError:
        raise ValueError(
            "AI returned invalid JSON. Please try again."
        )

    # Validate response structure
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
                f"AI response is missing section: {key}"
            )

    # Return generated study pack
    return result


# ==========================================
# STEP 3: MAIN AI WORKFLOW
# ==========================================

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

    if not api_key:
        raise ValueError(
            "Please provide your Groq API key."
        )

    # STEP 1: Get source material
    if uploaded_file:

        source_text = extract_document_text(
            uploaded_file
        )

    else:

        if not topic.strip():
            raise ValueError(
                "Please enter a study topic."
            )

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

    # STEP 3: Return final result
    return study_pack
