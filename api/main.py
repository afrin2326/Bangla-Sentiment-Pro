
from fastapi import FastAPI
from api.chat import router as chat_router
from api.owner_chat import router as owner_chat_router

import torch
import joblib
from transformers import AutoTokenizer

from src.model.architecture import BanglaSentimentEmotionModel

from src.utils.helpers import (
    save_to_db,
    save_customer_feedback,
    get_customer_feedback_records,
    update_customer_feedback_analysis
)


# =========================================================
# FASTAPI APPLICATION
# =========================================================

app = FastAPI(
    title="Bangla Sentiment Pro API",
    description=(
        "Bangla Sentiment, Emotion Detection, Customer RAG "
        "and Owner AI Assistant"
    ),
    version="2.2.0"
)


# =========================================================
# 1. REGISTER CHAT ROUTERS
# =========================================================

# Customer AI Assistant
app.include_router(chat_router)

# Owner AI Assistant
app.include_router(owner_chat_router)


# =========================================================
# 2. SETUP COMPUTATION DEVICE
# =========================================================

device = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)


# =========================================================
# 3. LOAD BANGLABERT COMPONENTS
# =========================================================

tokenizer = AutoTokenizer.from_pretrained(
    "csebuetnlp/banglabert"
)

model = BanglaSentimentEmotionModel(
    num_sentiments=5,
    num_emotions=7
)

model.load_state_dict(
    torch.load(
        "./models/model_state.pt",
        map_location=device
    ),
    strict=False
)

model.to(device)
model.eval()


# =========================================================
# 4. LOAD LABEL ENCODERS
# =========================================================

s_le = joblib.load(
    "./models/sentiment_encoder.pkl"
)

e_le = joblib.load(
    "./models/emotion_encoder.pkl"
)


# =========================================================
# 5. ROOT / HEALTH CHECK ENDPOINT
# =========================================================

@app.get("/")
async def root():

    return {
        "status": "Online",
        "message": "Bangla Sentiment Pro API is ready!",

        "services": [
            "Sentiment Detection",
            "Emotion Detection",
            "Customer AI Assistant",
            "Owner AI Assistant",
            "Customer Feedback Management"
        ],

        "endpoints": {
            "sentiment_emotion": "/predict",
            "customer_feedback": "/feedback",
            "customer_chatbot": "/chat",
            "owner_assistant": "/owner-chat",
            "owner_feedback": "/owner-feedback",
            "analyze_feedback": "/owner-feedback/analyze",
            "documentation": "/docs"
        }
    }


# =========================================================
# 6. SENTIMENT AND EMOTION PREDICTION
# Existing prediction functionality
# =========================================================

@app.post("/predict")
async def predict(data: dict):

    text = data.get("text", "")

    if not isinstance(text, str) or not text.strip():

        return {
            "error": "No text provided"
        }

    # Tokenization
    inputs = tokenizer(
        text,
        return_tensors="pt",
        truncation=True,
        max_length=128
    ).to(device)

    # Model inference
    with torch.no_grad():

        s_logits, e_logits = model(
            inputs["input_ids"],
            inputs["attention_mask"]
        )

    # Get prediction indexes
    s_idx = torch.argmax(s_logits).item()
    e_idx = torch.argmax(e_logits).item()

    # Convert indexes into labels
    s_label = s_le.inverse_transform([s_idx])[0]
    e_label = e_le.inverse_transform([e_idx])[0]

    # Save prediction in existing predictions table
    try:

        save_to_db(
            text,
            s_label,
            e_label
        )

    except Exception as db_error:

        print(
            f"Warning: Could not save prediction: {db_error}"
        )

    return {
        "text": text,
        "sentiment": s_label,
        "emotion": e_label
    }


# =========================================================
# 7. CUSTOMER FEEDBACK SUBMISSION
# =========================================================

@app.post("/feedback")
async def submit_customer_feedback(data: dict):

    feedback_text = data.get("feedback_text", "")

    if (
        not isinstance(feedback_text, str)
        or not feedback_text.strip()
    ):

        return {
            "success": False,
            "message": "Please provide your feedback."
        }

    try:

        saved = save_customer_feedback(
            feedback_text.strip()
        )

        if not saved:

            return {
                "success": False,
                "message": "Could not save your feedback."
            }

        return {
            "success": True,
            "message": "Thank you! Your feedback has been submitted successfully."
        }

    except Exception as e:

        print(f"Customer feedback error: {e}")

        return {
            "success": False,
            "message": "An error occurred while submitting feedback."
        }


# =========================================================
# 8. GET CUSTOMER FEEDBACK FOR OWNER DASHBOARD
# =========================================================

@app.get("/owner-feedback")
async def owner_feedback():

    try:

        feedbacks = get_customer_feedback_records()

        if feedbacks is None:

            return {
                "success": False,
                "message": "Could not retrieve customer feedback."
            }

        return {
            "success": True,
            "total": len(feedbacks),
            "feedbacks": feedbacks
        }

    except Exception as e:

        print(f"Owner feedback error: {e}")

        return {
            "success": False,
            "message": "Error retrieving customer feedback."
        }


# =========================================================
# 9. ANALYZE PENDING CUSTOMER FEEDBACK
# Uses the existing BanglaBERT model
# =========================================================

@app.post("/owner-feedback/analyze")
async def analyze_customer_feedback():

    try:

        feedbacks = get_customer_feedback_records()

        if feedbacks is None:

            return {
                "success": False,
                "message": "Could not retrieve feedback."
            }

        # Select feedback records that have not been analyzed
        pending_feedbacks = [
            item for item in feedbacks
            if not item["sentiment"] or not item["emotion"]
        ]

        analyzed_count = 0
        failed_count = 0

        for item in pending_feedbacks:

            try:

                feedback_text = item["feedback_text"]

                # Tokenization
                inputs = tokenizer(
                    feedback_text,
                    return_tensors="pt",
                    truncation=True,
                    max_length=128
                ).to(device)

                # BanglaBERT inference
                with torch.no_grad():

                    s_logits, e_logits = model(
                        inputs["input_ids"],
                        inputs["attention_mask"]
                    )

                # Get prediction indexes
                s_idx = torch.argmax(s_logits).item()
                e_idx = torch.argmax(e_logits).item()

                # Convert indexes into labels
                sentiment = s_le.inverse_transform(
                    [s_idx]
                )[0]

                emotion = e_le.inverse_transform(
                    [e_idx]
                )[0]

                # Update customer_feedback table
                saved = update_customer_feedback_analysis(
                    item["id"],
                    sentiment,
                    emotion
                )

                if saved:
                    analyzed_count += 1
                else:
                    failed_count += 1

            except Exception as item_error:

                failed_count += 1

                print(
                    f"Feedback ID {item['id']} analysis error: "
                    f"{item_error}"
                )

        return {
            "success": True,
            "total_pending": len(pending_feedbacks),
            "analyzed": analyzed_count,
            "failed": failed_count,
            "message": (
                f"{analyzed_count} feedback analyzed successfully."
            )
        }

    except Exception as e:

        print(f"Feedback analysis error: {e}")

        return {
            "success": False,
            "message": "Feedback analysis failed."
        }
