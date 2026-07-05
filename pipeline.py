import os
import random
from dotenv import load_dotenv
from backend.preprocess import clean_text

load_dotenv()

# -----------------------------
# SAFE MODE / OPENAI SETUP
# -----------------------------
OPENAI_KEY = os.getenv("OPENAI_API_KEY")

USE_AI = False
client = None

if OPENAI_KEY:
    try:
        from openai import OpenAI
        client = OpenAI(api_key=OPENAI_KEY)
        USE_AI = True
    except:
        USE_AI = False


# -----------------------------
# DATASET LOADER
# -----------------------------
def load_dataset():
    file_path = os.path.join("dataset", "sample_emails.txt")

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return [line.strip() for line in f.readlines()]
    except:
        return [
            "Mobile Launch Offer - 50% discount",
            "Diwali Sale - Mega electronics deals",
            "Fitness App Launch - AI tracking",
            "Online Course Launch - Learn AI easily"
        ]


# -----------------------------
# CTA GENERATION
# -----------------------------
def generate_cta(text):
    text = text.lower()

    if any(w in text for w in ["sale", "offer", "discount", "deal"]):
        return "Grab Offer Now"
    elif any(w in text for w in ["course", "learn"]):
        return "Start Learning Today"
    elif any(w in text for w in ["app", "mobile"]):
        return "Download Now"
    else:
        return random.choice([
            "Click for Details",
            "Explore Now",
            "Unlock Offer",
            "Shop Now",
            "Visit Store"
        ])


# -----------------------------
# SENTIMENT ANALYSIS (RULE-BASED)
# -----------------------------
def detect_sentiment(text):
    text = text.lower()

    product_words = ["chair", "table", "bike", "bicycle", "pen", "laptop", "phone"]

    if any(w in text for w in ["sale", "offer", "discount", "deal"]) or any(w in text for w in product_words):
        return "promotional 🔥"

    elif any(w in text for w in ["launch", "new", "introducing"]):
        return "announcement 📢"

    elif any(w in text for w in ["learn", "course", "training"]):
        return "educational 📘"

    else:
        return "promotional 🔥"


# -----------------------------
# AI / LOCAL GENERATION
# -----------------------------
def generate_email_with_ai(text):

    title = text.title()

    # LOCAL MODE (FAST)
    if not USE_AI:
        return f"""
Subject: Exclusive Deal on {title}
Body: Hi! Grab this amazing opportunity for {title}. Limited time offer available now. Hurry up!
CTA: Shop Now
"""

    # AI MODE
    prompt = f"""
Write a marketing email.

INPUT: {text}

STRICT FORMAT:
Subject: ...
Body: ...
CTA: ...
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        temperature=0.7,
        messages=[
            {"role": "system", "content": "You are a marketing expert."},
            {"role": "user", "content": prompt}
        ]
    )

    return response.choices[0].message.content


# -----------------------------
# AI OUTPUT PARSER
# -----------------------------
def parse_ai_output(ai_text):

    subject, body, cta = "", "", ""
    current = None

    for line in ai_text.split("\n"):
        line_clean = line.strip()

        if line_clean.lower().startswith("subject"):
            subject = line_clean.split(":", 1)[-1].strip()
            current = "subject"

        elif line_clean.lower().startswith("body"):
            body = line_clean.split(":", 1)[-1].strip()
            current = "body"

        elif line_clean.lower().startswith("cta"):
            cta = line_clean.split(":", 1)[-1].strip()
            current = "cta"

        else:
            if current == "body":
                body += " " + line_clean

    return subject, body, cta


# -----------------------------
# MAIN PIPELINE
# -----------------------------
def email_pipeline(text):

    if not text or text.strip() == "":
        text = "Exciting Product Update"

    cleaned = clean_text(text)
    sentiment = detect_sentiment(cleaned)

    try:
        ai_output = generate_email_with_ai(cleaned)

        subject, body, cta = parse_ai_output(ai_output)

        # CLEANING
        subject = subject.split("|")[0].strip() if subject else ""
        subject = subject.replace("tone:", "").title()

        body = body.replace("| tone:", "").strip() if body else ""

        # FALLBACKS
        if not subject:
            subject = f"Exclusive Offer on {cleaned.title()}"

        if not cta:
            cta = generate_cta(cleaned)

        return {
            "subject": subject,
            "body": body,
            "cta": cta,
            "sentiment": sentiment,
            "mode": "AI" if USE_AI else "LOCAL"
        }

    except Exception:
        return {
            "subject": f"Exclusive Update: {cleaned.title()}",
            "body": f"Hi! Grab {cleaned} offer now. Limited time deal.",
            "cta": generate_cta(cleaned),
            "sentiment": sentiment,
            "mode": "FALLBACK"
        }