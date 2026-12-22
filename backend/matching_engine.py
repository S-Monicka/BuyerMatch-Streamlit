
from difflib import SequenceMatcher
import re


# ==========================================================
# BUYERMATCH - INTELLIGENT ARTISAN MATCHING ENGINE
# ==========================================================

WEIGHTS = {
    "Product relevance": 30,
    "Budget compatibility": 25,
    "Production capacity": 15,
    "Delivery compatibility": 15,
    "Preferred craft": 10,
    "Availability": 5,
}

MAXIMUM_SCORE = sum(WEIGHTS.values())


# ==========================================================
# PRODUCT AND CRAFT SYNONYMS
# ==========================================================

SYNONYM_GROUPS = [
    {
        "clay", "pottery", "terracotta", "earthenware",
        "ceramic", "mud"
    },
    {
        "pot", "pots", "planter", "planters",
        "vessel", "vessels", "urn", "urns"
    },
    {
        "shawl", "shawls", "stole", "stoles",
        "scarf", "scarves", "wrap", "wraps"
    },
    {
        "textile", "textiles", "fabric", "fabrics",
        "handloom", "woven", "weaving"
    },
    {
        "basket", "baskets", "basketry",
        "bamboo", "wicker"
    },
    {
        "wood", "wooden", "timber", "woodcraft",
        "carving", "carved"
    },
    {
        "jewellery", "jewelry", "ornament",
        "ornaments", "accessory", "accessories"
    },
    {
        "necklace", "necklaces", "pendant", "pendants"
    },
]

STOP_WORDS = {
    "a", "an", "the", "for", "of", "in", "on",
    "with", "and", "or", "to", "by", "from",
    "some", "any", "looking", "need", "want",
    "find", "buy", "purchase", "handmade",
    "traditional", "beautiful"
}


# ==========================================================
# BASIC HELPERS
# ==========================================================

def _number(value):
    try:
        if value is None or value == "":
            return None

        result = float(value)

        if result < 0:
            return None

        return result

    except (TypeError, ValueError):
        return None


def _normalise(value):
    return re.sub(
        r"[^a-z0-9\s]",
        " ",
        str(value or "").lower()
    ).strip()


def _tokens(value):
    return {
        word
        for word in _normalise(value).split()
        if word and word not in STOP_WORDS
    }


def _related_words(word):
    word = word.lower()

    for group in SYNONYM_GROUPS:
        if word in group:
            return group

    return {word}


def _concept_matches(query_word, candidate_words):
    related = _related_words(query_word)

    if related.intersection(candidate_words):
        return True

    for candidate in candidate_words:
        similarity = SequenceMatcher(
            None,
            query_word,
            candidate
        ).ratio()

        if similarity >= 0.88:
            return True

    return False


# ==========================================================
# PRODUCT RELEVANCE
# ==========================================================

def relevance_score(requested, product_name, description=""):

    query_words = _tokens(requested)

    candidate_words = _tokens(
        f"{product_name or ''} {description or ''}"
    )

    if not query_words or not candidate_words:
        return 0.0

    matched = sum(
        1
        for word in query_words
        if _concept_matches(word, candidate_words)
    )

    # Every meaningful requested concept must match.
    if matched != len(query_words):
        return 0.0

    return 30.0


# ==========================================================
# CRAFT PREFERENCE
# ==========================================================

def _craft_matches(preferred_craft, actual_craft):

    preferred_words = _tokens(preferred_craft)
    actual_words = _tokens(actual_craft)

    if not preferred_words:
        return True

    if not actual_words:
        return False

    # A craft preference matches when at least one
    # meaningful craft concept matches.
    return any(
        _concept_matches(word, actual_words)
        for word in preferred_words
    )


# ==========================================================
# AVAILABILITY HELPER
# ==========================================================

def _is_available(value):

    if value is True:
        return True

    if isinstance(value, str):
        return value.strip().lower() in {
            "true", "yes", "available", "in stock", "1"
        }

    if isinstance(value, (int, float)):
        return value == 1

    return False


# ==========================================================
# SCORE ONE PRODUCT
# ==========================================================

def score_product(product, request):

    quantity = int(request["quantity"])
    budget = float(request["budget"])
    max_days = int(request["max_delivery_days"])

    requested_product = str(
        request["product"]
    ).strip()

    preferred_craft = str(
        request.get("preferred_craft")
        or "Any Traditional Craft"
    ).strip().lower()

    unit_price = _number(product.get("price"))
    capacity = _number(product.get("capacity"))
    delivery_days = _number(product.get("delivery_days"))

    available = _is_available(
        product.get("availability")
    )

    name = product.get("name", "")
    description = product.get("description", "")

    craft = str(
        product.get("craft") or ""
    ).strip().lower()

    total_cost = (
        unit_price * quantity
        if unit_price is not None
        else None
    )

    # ------------------------------------------------------
    # 1. PRODUCT RELEVANCE - 30 POINTS
    # ------------------------------------------------------

    relevance = relevance_score(
        requested_product,
        name,
        description
    )

    # ------------------------------------------------------
    # 2. BUDGET - 25 POINTS
    # ------------------------------------------------------

    if total_cost is None:
        budget_points = 0.0

    elif total_cost <= budget:
        budget_points = 25.0

    else:
        budget_points = 0.0

    # ------------------------------------------------------
    # 3. PRODUCTION CAPACITY - 15 POINTS
    # ------------------------------------------------------

    if capacity is not None and capacity >= quantity:
        capacity_points = 15.0

    elif capacity is not None and quantity > 0:
        capacity_points = round(
            15 * capacity / quantity,
            2
        )

    else:
        capacity_points = 0.0

    # ------------------------------------------------------
    # 4. DELIVERY - 15 POINTS
    # ------------------------------------------------------

    if delivery_days is not None and delivery_days <= max_days:
        delivery_points = 15.0

    elif (
        delivery_days is not None
        and delivery_days > 0
        and max_days > 0
    ):
        delivery_points = round(
            15 * max_days / delivery_days,
            2
        )

    else:
        delivery_points = 0.0

    # ------------------------------------------------------
    # 5. CRAFT PREFERENCE - 10 POINTS
    # ------------------------------------------------------

    no_craft_preference = preferred_craft in {
        "",
        "any",
        "any traditional craft",
        "no preference"
    }

    if no_craft_preference:
        craft_points = 10.0

    else:
        craft_points = (
            10.0
            if _craft_matches(preferred_craft, craft)
            else 0.0
        )

    # ------------------------------------------------------
    # 6. AVAILABILITY - 5 POINTS
    # ------------------------------------------------------

    availability_points = (
        5.0 if available else 0.0
    )

    # ------------------------------------------------------
    # SCORE CALCULATION
    # ------------------------------------------------------

    breakdown = {
        "Product relevance": round(relevance, 2),
        "Budget compatibility": round(budget_points, 2),
        "Production capacity": round(capacity_points, 2),
        "Delivery compatibility": round(delivery_points, 2),
        "Preferred craft": round(craft_points, 2),
        "Availability": round(availability_points, 2),
    }

    total_score = round(
        sum(breakdown.values()),
        2
    )

    total_score = min(
        MAXIMUM_SCORE,
        max(0.0, total_score)
    )

    maximum_points = WEIGHTS.copy()

    breakdown_details = {
        criterion: {
            "earned": breakdown[criterion],
            "maximum": maximum_points[criterion],
        }
        for criterion in breakdown
    }

    # ------------------------------------------------------
    # EXPLANATIONS
    # ------------------------------------------------------

    reasons = []
    blockers = []

    if relevance > 0:
        reasons.append(
            "The requested product matches the listing's "
            "name or description."
        )
    else:
        blockers.append(
            "The listing does not match the requested product."
        )

    if total_cost is None:
        blockers.append(
            "Product price is missing or invalid."
        )

    elif total_cost <= budget:
        reasons.append(
            f"Total order cost ₹{total_cost:,.2f} "
            f"is within the ₹{budget:,.2f} budget."
        )

    else:
        blockers.append(
            f"Total order cost ₹{total_cost:,.2f} "
            f"exceeds the ₹{budget:,.2f} budget."
        )

    if capacity is None:
        blockers.append(
            "Production capacity is not specified."
        )

    elif capacity >= quantity:
        reasons.append(
            f"Production capacity of {int(capacity)} "
            f"covers the requested {quantity} pieces."
        )

    else:
        blockers.append(
            f"Production capacity of {int(capacity)} "
            f"is below the requested {quantity} pieces."
        )

    if delivery_days is None:
        blockers.append(
            "Delivery time is not specified."
        )

    elif delivery_days <= max_days:
        reasons.append(
            f"Delivery in {int(delivery_days)} days "
            f"meets your {max_days}-day deadline."
        )

    else:
        blockers.append(
            f"Delivery takes {int(delivery_days)} days, "
            f"exceeding your {max_days}-day deadline."
        )

    if no_craft_preference:
        reasons.append(
            "No specific craft preference was selected."
        )

    elif craft_points > 0:
        reasons.append(
            f"Preferred craft matches: {product.get('craft')}."
        )

    else:
        blockers.append(
            f"The listed craft ({product.get('craft') or 'unspecified'}) "
            f"does not match your preferred craft."
        )

    if available:
        reasons.append(
            "The product is currently marked as available."
        )

    else:
        blockers.append(
            "The product is not currently marked as available."
        )

    # ------------------------------------------------------
    # ELIGIBILITY
    # ------------------------------------------------------

    eligible = (
        relevance > 0
        and total_cost is not None
        and total_cost <= budget
        and capacity is not None
        and capacity >= quantity
        and delivery_days is not None
        and delivery_days <= max_days
        and craft_points > 0
        and available
    )

    # ------------------------------------------------------
    # FINAL RESULT
    # ------------------------------------------------------

    return {
        "product": product,
        "score": total_score,
        "maximum_score": MAXIMUM_SCORE,
        "eligible": eligible,
        "total_cost": total_cost,
        "breakdown": breakdown,
        "breakdown_details": breakdown_details,
        "maximum_points": maximum_points,
        "reasons": reasons,
        "blockers": blockers,
    }


# ==========================================================
# MATCH ALL RELEVANT PRODUCTS
# ==========================================================

def match_products(products, request):

    results = []

    for product in products:

        # Only recommend products linked to an artisan.
        artisan_id = product.get("artisan_id")

        if artisan_id is None or str(artisan_id).strip() == "":
            continue

        result = score_product(product, request)

        # Never display unrelated products.
        if result["breakdown"]["Product relevance"] <= 0:
            continue

        results.append(result)

    # Eligible products first, then highest score.
    results.sort(
        key=lambda item: (
            item["eligible"],
            item["score"]
        ),
        reverse=True
    )

    return results


# ==========================================================
# MATCHING SUMMARY
# ==========================================================

def get_matching_summary(results):

    results = results or []

    eligible = [
        item for item in results
        if item.get("eligible")
    ]

    alternatives = [
        item for item in results
        if not item.get("eligible")
    ]

    return {
        "total_relevant": len(results),
        "eligible": len(eligible),
        "alternatives": len(alternatives),
        "best_score": (
            max(item.get("score", 0) for item in results)
            if results else 0
        ),
        "maximum_score": MAXIMUM_SCORE,
    }
