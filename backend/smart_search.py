
from backend.ai_assistant import _ask_gemini, get_ai_status


# ==========================================================
# BUYERMATCH - SMART PRODUCT SEARCH
# ==========================================================

SYNONYM_GROUPS = [
    {"pot", "pots", "planter", "planters", "vessel", "vessels", "urn"},
    {"pottery", "ceramic", "clay", "terracotta", "earthenware", "mud"},
    {"shawl", "shawls", "scarf", "scarves", "stole", "stoles", "wrap"},
    {"textile", "textiles", "fabric", "fabrics", "handloom", "woven", "weaving"},
    {"basket", "baskets", "basketry", "bamboo", "wicker"},
    {"wood", "wooden", "timber", "woodcraft", "carving", "carved"},
    {"jewellery", "jewelry", "ornament", "ornaments", "accessory", "accessories"},
    {"necklace", "necklaces", "pendant", "pendants"},
]

STOP_WORDS = {
    "the", "a", "an", "for", "of", "with", "and",
    "to", "in", "on", "looking", "find", "want",
    "need", "show", "me", "some", "please", "buy",
    "purchase", "handmade", "traditional", "beautiful"
}


# ==========================================================
# TEXT HELPERS
# ==========================================================

def normalise(value):
    return str(value or "").lower().strip()


def tokenize(value):
    text = normalise(value)

    for char in ",.!?;:/-_()[]{}":
        text = text.replace(char, " ")

    return {
        word for word in text.split()
        if word not in STOP_WORDS and len(word) > 2
    }


def _related_words(word):
    word = normalise(word)
    related = {word}

    for group in SYNONYM_GROUPS:
        if word in group:
            related.update(group)

    return related


def _concept_matches(word, candidate_words):
    return bool(_related_words(word) & candidate_words)


def expand_terms(query):
    original = tokenize(query)
    expanded = set(original)

    for word in original:
        expanded.update(_related_words(word))

    return expanded


# ==========================================================
# PRODUCT FIELD MAPPING
# Uses the fields expected by BuyerMatch products table:
# name, description, craft
# ==========================================================

def product_search_text(product):
    return " ".join([
        str(product.get("name") or ""),
        str(product.get("description") or ""),
        str(product.get("craft") or ""),
    ]).lower()


def _product_words(product):
    return (
        tokenize(product.get("name"))
        | tokenize(product.get("description"))
        | tokenize(product.get("craft"))
    )


def _matches_craft(product, craft):
    if not craft or normalise(craft) in {
        "all crafts",
        "any",
        "any traditional craft",
        "no preference"
    }:
        return True

    requested_words = tokenize(craft)
    actual_words = tokenize(product.get("craft"))

    if not requested_words or not actual_words:
        return False

    return all(
        _concept_matches(word, actual_words)
        for word in requested_words
    )


# ==========================================================
# OPTIONAL GEMINI SEARCH EXPANSION
# Gemini suggests related terms only.
# It does not create products or decide final relevance.
# ==========================================================

def expand_query_with_ai(query):
    if not query or not query.strip():
        return []

    try:
        status = get_ai_status()

        if not status.get("configured", False):
            return []

        prompt = f"""
Suggest up to 8 short search terms that are closely related
to the handmade product search below.

Search: "{query}"

Rules:
- Return only comma-separated terms.
- Suggest product names, materials or craft-related terms.
- Do not suggest unrelated products.
- Do not include explanations.
"""

        response = _ask_gemini(prompt)

        if not response:
            return []

        return list(tokenize(response))[:8]

    except Exception:
        return []


# ==========================================================
# SEARCH SCORING
# ==========================================================

def score_search_result(product, query, expanded_terms=None):
    query_words = tokenize(query)

    if not query_words:
        return 0.0

    name_words = tokenize(product.get("name"))
    description_words = tokenize(product.get("description"))
    craft_words = tokenize(product.get("craft"))

    name_matches = sum(
        1 for word in query_words
        if _concept_matches(word, name_words)
    )

    description_matches = sum(
        1 for word in query_words
        if _concept_matches(word, description_words)
    )

    craft_matches = sum(
        1 for word in query_words
        if _concept_matches(word, craft_words)
    )

    ai_words = set()

    if expanded_terms:
        if isinstance(expanded_terms, str):
            ai_words = tokenize(expanded_terms)
        else:
            for term in expanded_terms:
                ai_words.update(tokenize(term))

    # AI suggestions only provide a small ranking boost.
    # They cannot make an unrelated listing relevant.
    ai_matches = sum(
        1 for word in ai_words
        if _concept_matches(word, name_words | craft_words)
    )

    total = len(query_words)

    score = (
        (name_matches / total) * 60
        + (description_matches / total) * 20
        + (craft_matches / total) * 10
        + min(ai_matches * 2, 10)
    )

    return round(min(score, 100), 2)


# ==========================================================
# RELEVANCE FILTER
# ==========================================================

def is_search_relevant(product, query, expanded_terms=None):
    query_words = tokenize(query)

    if not query_words:
        return True

    name_words = tokenize(product.get("name"))
    description_words = tokenize(product.get("description"))
    craft_words = tokenize(product.get("craft"))

    all_product_words = (
        name_words | description_words | craft_words
    )

    matched = [
        word for word in query_words
        if _concept_matches(word, all_product_words)
    ]

    # Short searches must match every meaningful search term.
    if len(query_words) <= 2:
        return len(matched) == len(query_words)

    # Longer searches require at least 60% of terms to match.
    required = max(2, round(len(query_words) * 0.6))

    # At least one requested concept must match the product name.
    name_match = any(
        _concept_matches(word, name_words)
        for word in query_words
    )

    return len(matched) >= required and name_match


# ==========================================================
# MAIN SMART SEARCH
# ==========================================================

def smart_search(
    products,
    query,
    craft=None,
    limit=30,
    use_ai=True
):
    if not products:
        return []

    try:
        limit = max(1, int(limit))
    except (TypeError, ValueError):
        limit = 30

    # Only display products connected to registered artisans.
    valid_products = [
        product for product in products
        if product.get("artisan_id")
    ]

    # Apply selected craft filter.
    valid_products = [
        product for product in valid_products
        if _matches_craft(product, craft)
    ]

    # Empty search displays all products matching the craft filter.
    if not query or not query.strip():
        return [
            product.copy()
            for product in valid_products[:limit]
        ]

    ai_terms = expand_query_with_ai(query) if use_ai else []

    expanded_terms = expand_terms(query) | set(ai_terms)

    results = []

    for product in valid_products:

        # AI terms cannot make an unrelated listing relevant.
        if not is_search_relevant(product, query):
            continue

        result = product.copy()

        result["_search_score"] = score_search_result(
            product,
            query,
            expanded_terms
        )

        result["_search_reason"] = (
            f"Relevant product match for: {query}"
        )

        results.append(result)

    results.sort(
        key=lambda item: item.get("_search_score", 0),
        reverse=True
    )

    return results[:limit]


# ==========================================================
# PERSONALIZED RECOMMENDATIONS
# ==========================================================

def personalized_recommendations(
    products,
    buyer_request=None,
    match_results=None,
    limit=10
):
    if not products:
        return []

    valid_products = [
        product for product in products
        if product.get("artisan_id")
    ]

    # Prefer the actual matching engine's results.
    if match_results:
        ranked = []

        for match in match_results:
            product = match.get("product", match)

            if not product.get("artisan_id"):
                continue

            result = product.copy()

            result["_recommendation_score"] = match.get(
                "score",
                match.get("match_score", 0)
            )

            ranked.append(result)

        ranked.sort(
            key=lambda item: item.get(
                "_recommendation_score", 0
            ),
            reverse=True
        )

        return ranked[:limit]

    # Fallback when matching results are not available.
    buyer_request = buyer_request or {}

    requested_product = buyer_request.get("product", "")
    requested_craft = buyer_request.get("preferred_craft", "")

    recommendations = []

    for product in valid_products:

        if requested_product and not is_search_relevant(
            product,
            requested_product
        ):
            continue

        if requested_craft and not _matches_craft(
            product,
            requested_craft
        ):
            continue

        result = product.copy()

        result["_recommendation_score"] = (
            score_search_result(product, requested_product)
            if requested_product else 0
        )

        recommendations.append(result)

    recommendations.sort(
        key=lambda item: item.get(
            "_recommendation_score", 0
        ),
        reverse=True
    )

    return recommendations[:limit]


# ==========================================================
# SEARCH SUMMARY
# ==========================================================

def get_search_summary(results):
    if not results:
        return {
            "total": 0,
            "top_score": 0,
            "average_score": 0,
        }

    scores = [
        item.get("_search_score", 0)
        for item in results
    ]

    return {
        "total": len(results),
        "top_score": max(scores),
        "average_score": round(
            sum(scores) / len(scores), 2
        ),
    }
