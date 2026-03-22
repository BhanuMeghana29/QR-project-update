from transformers import pipeline
import re



# ✅ Lightweight model
summarizer = pipeline(
    "summarization",
    model="sshleifer/distilbart-cnn-6-6",
    device=-1
)




# -----------------------------
# Clean text
# -----------------------------
def clean_text(text):

    if not text:
        return ""

    # remove weird characters
    text = re.sub(r"[^\x00-\x7F]+", " ", text)

    # normalize spaces
    text = re.sub(r"\s+", " ", text)

    return text.strip()


# -----------------------------
# Format short text nicely
# -----------------------------
def format_short_text(text):

    lines = text.split("\n")

    # remove empty lines
    lines = [line.strip() for line in lines if line.strip()]

    # convert to bullet format
    formatted = "\n".join([f"• {line}" for line in lines])

    return formatted


# -----------------------------
# Generate summary
# -----------------------------
def generate_summary(text):

    if not text:
        return ""

    try:
        text = clean_text(text)

        # 🔥 IMPORTANT: HANDLE SHORT TEXT
        if len(text) < 100:
            print("⚠️ Text too short → skipping AI summary")

            return format_short_text(text)

        # limit input size
        text = text[:1000]

        result = summarizer(
            text,
            max_length=120,
            min_length=20,   # 🔥 reduced to avoid warning
            do_sample=False
        )

        summary = result[0]["summary_text"]

        print("✅ AI Summary generated:", summary[:100])

        return summary

    except Exception as e:

        print("❌ AI summarization failed:", e)

        return ""