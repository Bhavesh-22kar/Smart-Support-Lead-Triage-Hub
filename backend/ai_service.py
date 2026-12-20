import os
import json
import time
import logging
import random

from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types

# ---------------- CONFIGURATION ----------------

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s"
)

logger = logging.getLogger(__name__)

API_KEY = os.getenv("GEMINI_API_KEY")

PRIMARY_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
)

BACKUP_MODEL = os.getenv(
    "GEMINI_BACKUP_MODEL",
    "gemini-3.8-flash"
)

# Request timeout: 20 seconds
REQUEST_TIMEOUT = 20000

# Initialize Gemini client with timeout
try:
    client = (
        genai.Client(
            api_key=API_KEY,
            http_options=types.HttpOptions(
                timeout=REQUEST_TIMEOUT
            )
        )
        if API_KEY else None
    )

    if client:
        logger.info("Gemini client initialized successfully.")
    else:
        logger.error("GEMINI_API_KEY is missing.")

except Exception as e:
    logger.error("Gemini client initialization failed: %s", e)
    client = None


# ---------------- FALLBACK ----------------

def fallback_response():

    logger.warning(
        "Using safe fallback response. Manual review required."
    )

    return {
        "category": "Needs Manual Review",
        "urgency": "Medium",
        "summary": "AI analysis unavailable. Manual review required.",
        "suggested_reply": (
            "Thank you for contacting us. "
            "Our support team will review your inquiry "
            "and get back to you shortly."
        )
    }


# ---------------- AI PROMPT ----------------

def create_prompt(name, message):

    return f"""
You are an intelligent customer support AI assistant.

Analyze the following customer inquiry.

Customer Name: {name}

Customer Message: {message}

Classify into one category:
Sales, Support, Appointment, Billing, Spam.

Assign urgency:
Low, Medium, High.

Return ONLY valid JSON in this format:

{{
    "category": "Support",
    "urgency": "High",
    "summary": "Short inquiry summary",
    "suggested_reply": "Professional customer response"
}}

Instructions:
1. Identify the customer's main requirement.
2. Assign the correct category.
3. Determine urgency.
4. Write exactly one short sentence as summary.
5. Generate a professional suggested reply.
6. Return valid JSON only.
7. Do not include markdown or additional explanations.
"""


# ---------------- ERROR DETECTION ----------------

def get_error_type(error):

    error_text = str(error).lower()

    # Timeout errors
    if any(word in error_text for word in [
        "timeout",
        "timed out",
        "deadline exceeded"
    ]):
        return "timeout"

    # Rate limit errors
    if any(word in error_text for word in [
        "429",
        "resource_exhausted",
        "rate limit"
    ]):
        return "rate_limit"

    # Server errors
    if any(word in error_text for word in [
        "503",
        "unavailable",
        "500",
        "internal"
    ]):
        return "server_error"

    # JSON errors
    if isinstance(error, json.JSONDecodeError):
        return "invalid_json"

    return "other"


# ---------------- GEMINI REQUEST ----------------

def call_gemini(model, prompt):

    for attempt in range(3):

        try:

            logger.info(
                "Calling model %s (attempt %s/3)",
                model,
                attempt + 1
            )

            response = client.models.generate_content(
                model=model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.2,
                    max_output_tokens=500
                )
            )

            if not response.text:
                raise ValueError("Gemini returned an empty response.")

            # Parse JSON
            result = json.loads(response.text)

            if not isinstance(result, dict):
                raise ValueError("Gemini response must be a JSON object.")

            return result

        except Exception as e:

            error_type = get_error_type(e)

            logger.warning(
                "Gemini error | Model: %s | Type: %s | Details: %s",
                model,
                error_type,
                e
            )

            # Retry timeout errors
            if error_type == "timeout":

                if attempt < 2:

                    delay = (2 ** attempt) + random.uniform(0, 1)

                    logger.warning(
                        "Request timed out. Retrying in %.1f seconds.",
                        delay
                    )

                    time.sleep(delay)
                    continue

                logger.error("Gemini timeout retries exhausted.")
                raise

            # Retry temporary server errors
            elif error_type == "server_error":

                if attempt < 2:

                    delay = (2 ** attempt) + random.uniform(0, 1)

                    logger.warning(
                        "Gemini server unavailable. Retrying in %.1f seconds.",
                        delay
                    )

                    time.sleep(delay)
                    continue

                logger.error("Server error retries exhausted.")
                raise

            # Retry rate limits
            elif error_type == "rate_limit":

                if attempt < 2:

                    delay = (3 ** attempt) + random.uniform(0, 1)

                    logger.warning(
                        "Rate limit reached. Retrying in %.1f seconds.",
                        delay
                    )

                    time.sleep(delay)
                    continue

                logger.error("Rate limit retries exhausted.")
                raise

            # Invalid JSON or other errors
            else:
                logger.error(
                    "Gemini processing failed: %s",
                    error_type
                )
                raise

    raise RuntimeError("Gemini request attempts exhausted.")


# ---------------- RESULT VALIDATION ----------------

def validate_result(result):

    allowed_categories = [
        "Sales",
        "Support",
        "Appointment",
        "Billing",
        "Spam"
    ]

    allowed_urgencies = [
        "Low",
        "Medium",
        "High"
    ]

    category = result.get("category")
    urgency = result.get("urgency")
    summary = result.get("summary")
    suggested_reply = result.get("suggested_reply")

    if category not in allowed_categories:
        raise ValueError("Invalid category returned by Gemini.")

    if urgency not in allowed_urgencies:
        raise ValueError("Invalid urgency returned by Gemini.")

    if not isinstance(summary, str) or not summary.strip():
        raise ValueError("Missing or invalid summary.")

    if not isinstance(suggested_reply, str) or not suggested_reply.strip():
        raise ValueError("Missing or invalid suggested reply.")

    return {
        "category": category,
        "urgency": urgency,
        "summary": summary.strip(),
        "suggested_reply": suggested_reply.strip()
    }


# ---------------- MAIN ANALYSIS ----------------

def analyze_inquiry(name, message):

    if not client:

        logger.error("Gemini client unavailable.")
        return fallback_response()

    prompt = create_prompt(name, message)

    models = [PRIMARY_MODEL]

    if BACKUP_MODEL and BACKUP_MODEL != PRIMARY_MODEL:
        models.append(BACKUP_MODEL)

    for model in models:

        try:

            result = call_gemini(model, prompt)

            validated_result = validate_result(result)

            logger.info(
                "AI analysis completed successfully using %s",
                model
            )

            return validated_result

        except Exception as e:

            logger.error(
                "Model %s failed. Reason: %s",
                model,
                e
            )

            logger.info("Trying next available model if configured.")

    # All models failed
    logger.error(
        "All Gemini models failed. Applying fallback."
    )

    return fallback_response()