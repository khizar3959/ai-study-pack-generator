
import streamlit as st
import os
from workflow import run_study_workflow

st.set_page_config(
    page_title="AI Study Pack Generator",
    page_icon="📚",
    layout="wide"
)

# ---------------- PAGE DESIGN ----------------

st.title("📚 AI Study Pack Generator")
st.write("Transform any topic or study material into an AI-powered study pack.")

st.divider()

# ---------------- SIDEBAR ----------------


with st.sidebar:
    st.header("⚙️ Settings")

    groq_api_key = st.text_input(
        "Groq API Key",
        type="password",
        value=os.getenv("GROQ_API_KEY", "")
    )

    model = st.selectbox(
        "Groq AI Model",
        [
            "openai/gpt-oss-120b",
            "openai/gpt-oss-20b"
        ],
        index=0
    )

    st.info(
        "Your API key is used to generate your study pack."
    )


# ---------------- USER INPUT ----------------

st.header("1. Provide Study Material")

input_method = st.radio(
    "Choose your input method:",
    ["Enter a Topic", "Upload Study Material"],
    horizontal=True
)

topic = ""
uploaded_file = None

if input_method == "Enter a Topic":

    topic = st.text_input(
        "Enter your study topic",
        placeholder="e.g. Machine Learning, Human Anatomy, Physics..."
    )

    additional_instructions = st.text_area(
        "Additional instructions (optional)",
        placeholder="e.g. Explain for beginners, focus on exam preparation..."
    )

else:

    uploaded_file = st.file_uploader(
        "Upload your study material",
        type=["pdf", "docx", "txt"]
    )

    additional_instructions = st.text_area(
        "Additional instructions (optional)",
        placeholder="e.g. Create difficult MCQs and detailed explanations..."
    )

# ---------------- GENERATION SETTINGS ----------------

st.header("2. Customize Your Study Pack")

col1, col2, col3 = st.columns(3)

with col1:
    difficulty = st.selectbox(
        "Difficulty Level",
        ["Beginner", "Intermediate", "Advanced"]
    )

with col2:
    flashcard_count = st.slider(
        "Number of Flashcards",
        5, 30, 10
    )

with col3:
    quiz_count = st.slider(
        "Number of Quiz Questions",
        5, 30, 10
    )

generate = st.button(
    "✨ Generate Study Pack",
    type="primary",
    use_container_width=True
)

# ---------------- RUN AI WORKFLOW ----------------

if generate:

    if not groq_api_key:
        st.error("Please provide your Groq API key.")

    elif input_method == "Enter a Topic" and not topic.strip():
        st.warning("Please enter a study topic.")

    elif input_method == "Upload Study Material" and not uploaded_file:
        st.warning("Please upload a document.")

    else:

        with st.spinner("🤖 AI is preparing your study pack..."):

            try:

                result = run_study_workflow(
                    api_key=groq_api_key,
                    model=model,
                    topic=topic,
                    uploaded_file=uploaded_file,
                    difficulty=difficulty,
                    flashcard_count=flashcard_count,
                    quiz_count=quiz_count,
                    additional_instructions=additional_instructions
                )

                st.session_state["study_pack"] = result

            except Exception as e:
                st.error(f"Generation failed: {str(e)}")

# ---------------- DISPLAY RESULTS ----------------

if "study_pack" in st.session_state:

    result = st.session_state["study_pack"]

    st.divider()
    st.header("3. Your Generated Study Pack")

    st.subheader("📖 Overview")
    st.write(result.get("overview", ""))

    with st.expander("📚 Detailed Summary", expanded=True):
        st.write(result.get("summary", ""))

    with st.expander("💡 Key Concepts", expanded=True):

        for item in result.get("key_concepts", []):
            st.markdown(f"**{item.get('concept', '')}**")
            st.write(item.get("explanation", ""))
            st.divider()

    with st.expander("🧠 Flashcards", expanded=True):

        for i, card in enumerate(result.get("flashcards", []), 1):
            with st.container(border=True):
                st.markdown(f"**Card {i}: {card.get('question', '')}**")
                st.write(f"Answer: {card.get('answer', '')}")

    with st.expander("📝 Quiz / MCQs", expanded=True):

        for i, question in enumerate(result.get("quiz", []), 1):

            st.markdown(
                f"**Q{i}. {question.get('question', '')}**"
            )

            for option in question.get("options", []):
                st.write(f"- {option}")

            with st.popover("Show Answer"):
                st.success(
                    f"Correct answer: {question.get('answer', '')}"
                )
                st.write(question.get("explanation", ""))

    with st.expander("📅 Revision Plan", expanded=True):

        for day in result.get("revision_plan", []):
            st.markdown(
                f"**{day.get('day', '')}** — {day.get('task', '')}"
            )

    # ---------------- DOWNLOAD ----------------

    st.divider()

    st.subheader("📥 Download Study Pack")

    import json

    markdown_content = f"""# AI Study Pack

## Overview
{result.get('overview', '')}

## Summary
{result.get('summary', '')}

## Key Concepts
"""

    for item in result.get("key_concepts", []):
        markdown_content += (
            f"\n### {item.get('concept', '')}\n"
            f"{item.get('explanation', '')}\n"
        )

    markdown_content += "\n## Flashcards\n"

    for card in result.get("flashcards", []):
        markdown_content += (
            f"\n**Q:** {card.get('question', '')}\n"
            f"**A:** {card.get('answer', '')}\n"
        )

    markdown_content += "\n## Quiz\n"

    for question in result.get("quiz", []):
        markdown_content += (
            f"\n**{question.get('question', '')}**\n"
        )

        for option in question.get("options", []):
            markdown_content += f"- {option}\n"

        markdown_content += (
            f"\nAnswer: {question.get('answer', '')}\n"
            f"Explanation: {question.get('explanation', '')}\n"
        )

    markdown_content += "\n## Revision Plan\n"

    for day in result.get("revision_plan", []):
        markdown_content += (
            f"\n- **{day.get('day', '')}:** "
            f"{day.get('task', '')}\n"
        )

    col1, col2 = st.columns(2)

    with col1:
        st.download_button(
            "⬇️ Download Markdown",
            markdown_content,
            file_name="ai_study_pack.md",
            mime="text/markdown",
            use_container_width=True
        )

    with col2:
        st.download_button(
            "⬇️ Download JSON",
            json.dumps(result, indent=4),
            file_name="ai_study_pack.json",
            mime="application/json",
            use_container_width=True
        )
