
import json
import os
import re

from dotenv import load_dotenv

load_dotenv()


# ==========================================================
# BUYERMATCH AI ASSISTANT
# ==========================================================

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()

DEFAULT_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-2.5-flash"
)


# ==========================================================
# GEMINI CONNECTION
# ==========================================================

def _get_gemini_client():
    """
    Create a Gemini client only when an API key is configured.

    Returns None when Gemini is unavailable.
    """

    if not GEMINI_API_KEY:
        return None

    try:
        from google import genai

        return genai.Client(api_key=GEMINI_API_KEY)

    except ImportError:
        return None

    except Exception:
        return None


def _ask_gemini(prompt):
    """
    Send a prompt to Gemini.

    Returns None if the API is unavailable or an error occurs.
    """

    client = _get_gemini_client()

    if client is None:
        return None

    try:
        response = client.models.generate_content(
            model=DEFAULT_MODEL,
            contents=prompt,
        )

        answer = getattr(response, "text", None)

        if answer:
            return answer.strip()

    except Exception:
        return None

    return None


# ==========================================================
# REQUIREMENT EXTRACTION
# ==========================================================

def _extract_number(text, patterns):
    """Find the first number matching one of the supplied patterns."""

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)

        if match:
            try:
                return float(match.group(1).replace(",", ""))
            except (TypeError, ValueError):
                continue

    return None


def _extract_budget(text):
    """Extract an approximate buyer budget."""

    patterns = [
        r"(?:budget|under|within|maximum|max|upto|up to)"
        r"\s*(?:of\s*)?(?:₹|rs\.?|inr)?\s*([\d,]+)",

        r"(?:₹|rs\.?|inr)\s*([\d,]+)",

        r"([\d,]+)\s*(?:rupees|rs|inr)",
    ]

    return _extract_number(text, patterns)


def _extract_quantity(text):
    """Extract the requested product quantity."""

    patterns = [
        r"(\d[\d,]*)\s*(?:pieces|piece|pcs|units|items|products)",
        r"(?:quantity|qty|need|want|order)\s*(?:of\s*)?"
        r"(\d[\d,]*)",
    ]

    value = _extract_number(text, patterns)

    return int(value) if value is not None else None


def _extract_delivery_days(text):
    """Extract the requested delivery period."""

    patterns = [
        r"(?:within|in|under|before)\s*(\d+)\s*days",
        r"(\d+)\s*days",
    ]

    value = _extract_number(text, patterns)

    return int(value) if value is not None else None


def _extract_craft(text):
    """Identify a common craft preference."""

    craft_keywords = {
        "pottery": [
            "pottery", "potter", "clay", "terracotta"
        ],
        "handloom": [
            "handloom", "weaving", "woven"
        ],
        "textiles": [
            "textile", "fabric", "shawl", "scarf"
        ],
        "wood carving": [
            "wood carving", "wooden craft", "woodwork"
        ],
        "bamboo craft": [
            "bamboo", "basketry", "wicker"
        ],
        "metal craft": [
            "metal craft", "metalwork", "brass"
        ],
        "stone carving": [
            "stone carving", "stone craft"
        ],
    }

    lowered = text.lower()

    for craft, keywords in craft_keywords.items():
        if any(keyword in lowered for keyword in keywords):
            return craft

    return None


def _clean_product_phrase(text):
    """
    Remove requirement details from a buyer's sentence
    to produce a cleaner product search phrase.
    """

    cleaned = text.lower()

    removal_patterns = [
        r"(?:my\s+)?budget\s*(?:is|of|around)?\s*"
        r"(?:₹|rs\.?|inr)?\s*[\d,]+",

        r"(?:under|within|maximum|max|upto|up to)\s*"
        r"(?:₹|rs\.?|inr)?\s*[\d,]+",

        r"(?:₹|rs\.?|inr)\s*[\d,]+",

        r"\b\d[\d,]*\s*(?:pieces|piece|pcs|units|items)\b",

        r"\b\d+\s*days\b",

        r"\b(?:within|in|under)\s+\d+\s*days\b",

        r"\b(?:pottery|handloom|textiles|wood carving|"
        r"bamboo craft|metal craft|stone carving)\b",
    ]

    for pattern in removal_patterns:
        cleaned = re.sub(pattern, " ", cleaned, flags=re.IGNORECASE)

    filler_words = [
        "i am looking for",
        "i'm looking for",
        "i want",
        "i need",
        "looking for",
        "find me",
        "please find",
        "please",
        "can you find",
        "can you help me find",
        "i would like",
        "some",
        "around",
        "approximately",
        "of",
        "for",
    ]

    for phrase in filler_words:
        cleaned = cleaned.replace(phrase, " ")

    cleaned = re.sub(r"\s+", " ", cleaned)
    cleaned = cleaned.strip(" ,.-")

    return cleaned


# ==========================================================
# REQUIREMENT INTERPRETATION
# ==========================================================

def interpret_buyer_request(message):
    """
    Convert a natural-language buyer request into structured fields.

    Gemini is used when available.
    A local extraction fallback is provided.

    This function does not calculate artisan match scores.
    """

    if not message or not message.strip():
        return {
            "success": False,
            "message": "Please describe the product you need.",
            "requirements": {},
            "source": "local",
        }

    message = message.strip()

    local_budget = _extract_budget(message)
    local_quantity = _extract_quantity(message)
    local_days = _extract_delivery_days(message)
    local_craft = _extract_craft(message)
    local_product = _clean_product_phrase(message)

    local_requirements = {
        "product": local_product,
        "budget": local_budget,
        "quantity": local_quantity,
        "max_delivery_days": local_days,
        "preferred_craft": local_craft,
    }

    prompt = f"""
You are the requirement-understanding assistant for BuyerMatch,
an artisan marketplace.

Interpret the buyer's message into structured requirements.

Buyer message:
{message}

Return ONLY valid JSON with these keys:

{{
    "product": "short product name",
    "budget": number or null,
    "quantity": integer or null,
    "max_delivery_days": integer or null,
    "preferred_craft": "craft name or null"
}}

Rules:
- Do not invent missing values.
- Budget must be the total order budget, not unit price.
- Keep the product name specific.
- Use null for missing information.
- Do not create artisan recommendations.
- Do not invent product details.
- Do not include Markdown or explanations.
"""

    response = _ask_gemini(prompt)

    if response:

        try:
            cleaned = response.strip()

            if cleaned.startswith("```"):
                cleaned = re.sub(
                    r"^```(?:json)?\s*",
                    "",
                    cleaned
                )
                cleaned = re.sub(
                    r"\s*```$",
                    "",
                    cleaned
                )

            parsed = json.loads(cleaned)

            requirements = {
                "product": str(
                    parsed.get("product") or local_product
                ).strip(),

                "budget": _safe_number(
                    parsed.get("budget"),
                    local_budget
                ),

                "quantity": _safe_integer(
                    parsed.get("quantity"),
                    local_quantity
                ),

                "max_delivery_days": _safe_integer(
                    parsed.get("max_delivery_days"),
                    local_days
                ),

                "preferred_craft": (
                    parsed.get("preferred_craft")
                    or local_craft
                ),
            }

            return {
                "success": bool(requirements["product"]),
                "message": "Your requirements have been interpreted.",
                "requirements": requirements,
                "source": "gemini",
            }

        except (ValueError, TypeError, AttributeError):
            pass

    # Local fallback.
    return {
        "success": bool(local_product),
        "message": (
            "Your requirements were extracted using local text processing. "
            "Connect Gemini for more advanced natural-language understanding."
        ),
        "requirements": local_requirements,
        "source": "local",
    }


def _safe_number(value, fallback=None):
    if value is None:
        return fallback

    try:
        return float(value)
    except (TypeError, ValueError):
        return fallback


def _safe_integer(value, fallback=None):
    number = _safe_number(value, fallback)

    if number is None:
        return None

    return int(number)


# ==========================================================
# BUYER ASSISTANT RESPONSE
# ==========================================================

def answer_buyer_question(question, products=None, match_results=None):
    """
    Answer general buyer questions using available marketplace data.

    Recommendations must come from supplied product or match records.
    """

    if not question or not question.strip():
        return "Please enter a question."

    products = products or []
    match_results = match_results or []

    product_summary = []

    for product in products[:30]:

        product_summary.append({
            "name": product.get("name"),
            "craft": product.get("craft"),
            "price": product.get("price"),
            "capacity": product.get("capacity"),
            "delivery_days": product.get("delivery_days"),
            "availability": product.get("availability"),
            "description": product.get("description"),
        })

    match_summary = []

    for result in match_results[:15]:

        product = result.get("product", {})

        match_summary.append({
            "name": product.get("name"),
            "craft": product.get("craft"),
            "score": result.get("score"),
            "eligible": result.get("eligible"),
            "total_cost": result.get("total_cost"),
            "reasons": result.get("reasons", []),
            "blockers": result.get("blockers", []),
        })

    prompt = f"""
You are the BuyerMatch buyer assistant.

Help buyers understand artisan products, matching results,
budgets, quantities, delivery periods and the marketplace.

BUYER QUESTION:
{question}

AVAILABLE PRODUCT DATA:
{json.dumps(product_summary, ensure_ascii=False)}

CALCULATED MATCH RESULTS:
{json.dumps(match_summary, ensure_ascii=False)}

Rules:
1. Recommend only products included in the supplied data.
2. Never invent artisan names, prices, delivery dates or availability.
3. Explain that matching scores are calculated by the BuyerMatch
   weighted matching engine.
4. Do not claim that an unavailable product is available.
5. If there are no matching products, say so honestly.
6. Do not promise delivery or orders.
7. Use simple, helpful language.
8. If the question is unrelated to BuyerMatch, politely redirect it.
"""

    response = _ask_gemini(prompt)

    if response:
        return response

    return _local_buyer_answer(
        question,
        products,
        match_results
    )


def _local_buyer_answer(question, products, match_results):
    """Simple fallback when Gemini is not configured."""

    lowered = question.lower()

    if any(word in lowered for word in [
        "match", "recommend", "recommendation", "best artisan"
    ]):

        if not match_results:
            return (
                "There are no calculated matches available yet. "
                "Submit your product requirements under Find matches first."
            )

        best = match_results[0]
        product = best.get("product", {})

        return (
            f"The highest-ranked relevant listing is "
            f"{product.get('name', 'a product')}. "
            f"Its matching score is {best.get('score', 0):.1f}/100. "
            f"{'It meets all current requirements.' if best.get('eligible') else 'It does not meet every requirement, so review its blockers before contacting the artisan.'}"
        )

    if any(word in lowered for word in [
        "budget", "price", "cost"
    ]):

        return (
            "BuyerMatch compares the total order cost "
            "(unit price multiplied by quantity) against your budget. "
            "Enter your total budget when using Find matches."
        )

    if any(word in lowered for word in [
        "delivery", "days", "time"
    ]):

        return (
            "BuyerMatch compares each artisan's stated delivery period "
            "against your maximum acceptable delivery time. "
            "Confirm the final delivery date directly with the artisan."
        )

    if any(word in lowered for word in [
        "how", "work", "matching", "score"
    ]):

        return (
            "BuyerMatch compares six criteria: product relevance, "
            "budget compatibility, production capacity, delivery time, "
            "craft preference and availability. "
            "The final score is out of 100."
        )

    if products:
        return (
            f"There are currently {len(products)} product listing(s) "
            "available in the marketplace. You can explore them "
            "or submit your requirements to find relevant artisans."
        )

    return (
        "I can help explain BuyerMatch, product matching, budgets, "
        "artisan capacity and delivery requirements. "
        "Try asking a question about one of these topics."
    )


# ==========================================================
# AI MATCH EXPLANATION
# ==========================================================

def explain_matching_result(result):
    """
    Explain one already-calculated match.

    The AI explains the engine's result; it never changes the score.
    """

    if not result:
        return "No matching result was supplied."

    product = result.get("product", {})

    prompt = f"""
Explain this BuyerMatch result to a buyer in simple language.

Product:
{product.get('name')}

Craft:
{product.get('craft')}

Score:
{result.get('score')}/100

Eligible:
{result.get('eligible')}

Total order cost:
{result.get('total_cost')}

Reasons:
{json.dumps(result.get('reasons', []))}

Blockers:
{json.dumps(result.get('blockers', []))}

Explain:
- Why this product is relevant.
- What the score means.
- Which requirements are satisfied.
- What the buyer should confirm with the artisan.

Do not change or recalculate the score.
Do not invent information.
"""

    response = _ask_gemini(prompt)

    if response:
        return response

    reasons = result.get("reasons", [])
    blockers = result.get("blockers", [])

    explanation = [
        f"{product.get('name', 'This product')} received "
        f"{result.get('score', 0):.1f}/100."
    ]

    if reasons:
        explanation.append(
            "What fits: " + " ".join(reasons)
        )

    if blockers:
        explanation.append(
            "What needs attention: " + " ".join(blockers)
        )

    return "\n\n".join(explanation)


# ==========================================================
# AI STATUS
# ==========================================================

def get_ai_status():
    """Return the current assistant configuration status."""

    if not GEMINI_API_KEY:
        return {
            "configured": False,
            "provider": "Local fallback",
            "message": (
                "Gemini API key not configured. "
                "Basic local requirement extraction and responses are available."
            ),
        }

    client = _get_gemini_client()

    if client is None:
        return {
            "configured": False,
            "provider": "Local fallback",
            "message": (
                "Gemini package is unavailable. "
                "Install google-genai to enable Gemini."
            ),
        }

    return {
        "configured": True,
        "provider": "Google Gemini",
        "message": "Gemini is configured.",
    }
