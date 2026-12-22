
# ==========================================================
# BUYERMATCH AUTOMATED WORKFLOWS
# ==========================================================

def prepare_enquiry_confirmation(buyer_name, product_name):
    """Prepare a confirmation message for a buyer."""

    return {
        "title": "Enquiry submitted successfully",
        "message": (
            f"Hello {buyer_name}, your enquiry about "
            f"{product_name} has been submitted. "
            "The artisan can now review your request."
        ),
        "event": "enquiry_created",
    }


def prepare_artisan_notification(buyer_name, product_name):
    """Prepare notification content for an artisan."""

    return {
        "title": "New buyer enquiry",
        "message": (
            f"{buyer_name} has sent an enquiry about "
            f"{product_name}. Open your enquiries dashboard "
            "to review the request."
        ),
        "event": "new_enquiry",
    }


def classify_enquiry_status(status):
    """Return a user-friendly description of enquiry status."""

    status = str(status or "New").strip().lower()

    descriptions = {
        "new": "Waiting for the artisan to review the enquiry.",
        "contacted": "The artisan has contacted the buyer.",
        "accepted": "The artisan has accepted the enquiry.",
        "declined": "The artisan has declined the enquiry.",
        "completed": "The enquiry has been marked as completed.",
    }

    return descriptions.get(
        status,
        "The enquiry status has been updated."
    )


def get_unread_notifications(notifications):
    """Return notifications that have not been read."""

    return [
        item for item in (notifications or [])
        if not item.get("is_read", False)
    ]


def get_enquiry_counts(enquiries):
    """Calculate enquiry counts for workflow summaries."""

    counts = {
        "total": 0,
        "new": 0,
        "contacted": 0,
        "accepted": 0,
        "declined": 0,
        "completed": 0,
    }

    for enquiry in enquiries or []:
        status = str(
            enquiry.get("status") or "new"
        ).lower()

        counts["total"] += 1

        if status in counts:
            counts[status] += 1

    return counts


def should_notify_buyer(status):
    """Determine whether a status update is meaningful to the buyer."""

    return str(status or "").lower() in {
        "contacted",
        "accepted",
        "declined",
        "completed",
    }


def build_status_update(status, product_name=None):
    """Build a readable enquiry status update."""

    description = classify_enquiry_status(status)

    message = description

    if product_name:
        message = f"{product_name}: {description}"

    return {
        "status": str(status or "New"),
        "message": message,
        "notify_buyer": should_notify_buyer(status),
    }
