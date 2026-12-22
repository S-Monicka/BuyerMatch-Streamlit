
from collections import Counter
from datetime import datetime


# ==========================================================
# BUYERMATCH ANALYTICS
# ==========================================================

def _number(value, default=0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _date_key(value):
    if not value:
        return "Unknown"

    try:
        parsed = datetime.fromisoformat(
            str(value).replace("Z", "+00:00")
        )
        return parsed.strftime("%Y-%m")
    except (TypeError, ValueError):
        return "Unknown"


def marketplace_overview(products, reviews=None):
    """Calculate public marketplace statistics."""

    products = products or []
    reviews = reviews or []

    available = [
        p for p in products
        if p.get("availability") is True
    ]

    crafts = Counter(
        str(p.get("craft") or "Unspecified")
        for p in products
    )

    prices = [
        _number(p.get("price"))
        for p in products
        if _number(p.get("price")) > 0
    ]

    ratings = [
        _number(r.get("rating"))
        for r in reviews
        if _number(r.get("rating")) > 0
    ]

    return {
        "total_products": len(products),
        "available_products": len(available),
        "unavailable_products": len(products) - len(available),
        "craft_categories": len(crafts),
        "total_reviews": len(reviews),
        "average_rating": (
            round(sum(ratings) / len(ratings), 2)
            if ratings else 0
        ),
        "average_price": (
            round(sum(prices) / len(prices), 2)
            if prices else 0
        ),
        "craft_distribution": dict(crafts),
    }


def artisan_overview(products, enquiries, reviews):
    """Calculate statistics for one authenticated artisan."""

    products = products or []
    enquiries = enquiries or []
    reviews = reviews or []

    ratings = [
        _number(r.get("rating"))
        for r in reviews
        if _number(r.get("rating")) > 0
    ]

    statuses = Counter(
        str(e.get("status") or "New")
        for e in enquiries
    )

    return {
        "total_products": len(products),
        "available_products": sum(
            1 for p in products
            if p.get("availability") is True
        ),
        "total_enquiries": len(enquiries),
        "new_enquiries": sum(
            1 for e in enquiries
            if str(e.get("status") or "New").lower() == "new"
        ),
        "average_rating": (
            round(sum(ratings) / len(ratings), 2)
            if ratings else 0
        ),
        "total_reviews": len(reviews),
        "enquiry_status_distribution": dict(statuses),
    }


def monthly_enquiry_counts(enquiries):
    """Group enquiries by month."""

    counts = Counter()

    for enquiry in enquiries or []:
        key = _date_key(enquiry.get("created_at"))

        if key != "Unknown":
            counts[key] += 1

    return [
        {"month": month, "enquiries": count}
        for month, count in sorted(counts.items())
    ]


def product_craft_chart(products):
    """Prepare product counts grouped by craft."""

    counts = Counter(
        str(p.get("craft") or "Unspecified")
        for p in products or []
    )

    return [
        {"craft": craft, "products": count}
        for craft, count in counts.most_common()
    ]


def enquiry_status_chart(enquiries):
    """Prepare enquiry status distribution."""

    counts = Counter(
        str(e.get("status") or "New")
        for e in enquiries or []
    )

    return [
        {"status": status, "count": count}
        for status, count in counts.items()
    ]


def product_price_chart(products):
    """Prepare product name and price chart data."""

    output = []

    for product in products or []:
        price = _number(product.get("price"))

        if price > 0:
            output.append({
                "product": str(product.get("name") or "Product"),
                "price": price,
            })

    return sorted(
        output,
        key=lambda item: item["price"],
        reverse=True
    )


def rating_distribution(reviews):
    """Count reviews by star rating."""

    counts = Counter(
        int(_number(r.get("rating")))
        for r in reviews or []
        if 1 <= int(_number(r.get("rating"))) <= 5
    )

    return [
        {"rating": f"{stars} star", "reviews": counts.get(stars, 0)}
        for stars in range(1, 6)
    ]
