from transformers import pipeline
import re

print("Loading AI summarization model...")

# Lightweight summarization model (smaller RAM usage)
summarizer = pipeline(
    "summarization",
    model="sshleifer/distilbart-cnn-6-6",
    device=-1
)

print("AI model loaded.")


# -----------------------------
# Clean text
# -----------------------------
def clean_text(text):

    if not text:
        return ""

    text = re.sub(r"[^\x00-\x7F]+", " ", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()


# -----------------------------
# Generate summary
# -----------------------------
def generate_summary(text):

    if not text:
        return ""

    try:

        text = clean_text(text)

        # limit input length so model doesn't crash
        text = text[:1000]

        result = summarizer(
            text,
            max_length=120,
            min_length=30,
            do_sample=False
        )

        summary = result[0]["summary_text"]

        print("AI Summary generated:", summary[:100])

        return summary

    except Exception as e:

        print("AI summarization failed:", e)

        return ""