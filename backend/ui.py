
import pandas as pd
import streamlit as st
from html import escape

from backend.matching_engine import match_products
from backend.smart_search import smart_search


PHOTOS = {
    "hero": "https://images.unsplash.com/photo-1493106641515-6b5631de4bb9?w=1800&q=85",
    "pottery": "https://images.unsplash.com/photo-1578749556568-bc2c40e68b61?w=900&q=85",
    "textiles": "https://images.unsplash.com/photo-1605000797499-95a51c5269ae?w=900&q=85",
    "basket": "https://images.unsplash.com/photo-1590736969955-71cc94901144?w=900&q=85",
    "wood": "https://images.unsplash.com/photo-1610701596007-11502861dcfa?w=900&q=85",
}


# ==========================================================
# STYLING
# ==========================================================

def inject_styles():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600;700&display=swap');

    :root {
        --ivory:#F8F5EF;
        --cream:#EFE8DC;
        --terra:#A9553D;
        --terra2:#8F432F;
        --brown:#3B2C25;
        --muted:#88796D;
        --gold:#C49A55;
    }

    html, body, [class*="css"] {
        font-family:'DM Sans',sans-serif;
    }

    .stApp {
        background:var(--ivory);
        color:var(--brown);
    }

    h1,h2,h3 {
        font-family:'Playfair Display',serif !important;
        color:var(--brown);
        letter-spacing:-.02em;
    }

    h1 {
        font-size:clamp(2.2rem,4vw,3.7rem) !important;
        line-height:1.08 !important;
    }

    h2 {
        font-size:2rem !important;
    }

    p, label, .stMarkdown {
        color:var(--brown);
    }

    [data-testid="stSidebar"] {
        background:#F0E9DE;
        border-right:1px solid #E3D8C9;
    }

    [data-testid="stSidebar"] .block-container {
        padding-top:1.7rem;
    }

    .hero-wrap {
        position:relative;
        overflow:hidden;
        border-radius:28px;
        padding:clamp(28px,5vw,64px);
        min-height:390px;
        background:
            linear-gradient(100deg,rgba(43,30,24,.92),rgba(43,30,24,.62)),
            url('https://images.unsplash.com/photo-1493106641515-6b5631de4bb9?w=1800&q=85') center/cover;
        color:#FFF9F0;
        animation:fadeUp .7s ease both;
    }

    .hero-wrap h1 {
        color:#FFF9F0 !important;
        max-width:680px;
    }

    .hero-wrap p {
        color:#F1E5D7;
        max-width:580px;
        font-size:1.05rem;
        line-height:1.75;
    }

    .eyebrow {
        color:#D9B982;
        text-transform:uppercase;
        letter-spacing:.18em;
        font-size:11px;
        font-weight:700;
        margin-bottom:16px;
    }

    .hero-pill {
        display:inline-block;
        border:1px solid #FFFFFF55;
        border-radius:30px;
        padding:8px 13px;
        color:#F5EBDD;
        font-size:12px;
        margin-bottom:20px;
    }

    .section-kicker {
        color:var(--terra);
        text-transform:uppercase;
        letter-spacing:.15em;
        font-size:11px;
        font-weight:700;
        margin-bottom:6px;
    }

    .section-title {
        font-family:'Playfair Display',serif;
        font-size:30px;
        font-weight:600;
        color:var(--brown);
        margin:0 0 7px;
    }

    .muted {
        color:var(--muted);
    }

    .craft-card {
        background:#FFFDF9;
        border:1px solid #E9DFD2;
        border-radius:20px;
        overflow:hidden;
        transition:transform .25s ease,box-shadow .25s ease;
    }

    .craft-card:hover {
        transform:translateY(-5px);
        box-shadow:0 16px 35px #4B302018;
    }

    .craft-card img {
        width:100%;
        height:150px;
        object-fit:cover;
        display:block;
    }

    .craft-card-body {
        padding:15px 16px 17px;
    }

    .craft-card-body b {
        font-family:'Playfair Display',serif;
        font-size:19px;
    }

    .product-card {
        background:#FFFDFA;
        border:1px solid #E9DFD2;
        border-radius:20px;
        padding:14px;
        height:100%;
        transition:all .25s ease;
    }

    .product-card:hover {
        transform:translateY(-4px);
        box-shadow:0 15px 32px #4B302018;
        border-color:#D9BBA7;
    }

    .product-card img {
        width:100%;
        height:180px;
        object-fit:cover;
        border-radius:13px;
        margin-bottom:12px;
    }

    .product-card h3 {
        font-size:21px !important;
        margin:2px 0 5px;
    }

    .product-meta {
        color:#88796D;
        font-size:12px;
        line-height:1.7;
    }

    .story-panel {
        background:#EFE6D9;
        border-radius:24px;
        padding:28px;
    }

    .stat-panel {
        background:#FFFDFA;
        border:1px solid #E9DFD2;
        border-radius:18px;
        padding:18px;
        height:100%;
    }

    .stat-panel .big {
        font-family:'Playfair Display',serif;
        font-size:30px;
        color:var(--terra);
        font-weight:700;
    }

    .stat-panel .small {
        color:var(--muted);
        font-size:12px;
    }

    .match-card {
        background:#FFFDFA;
        border:1px solid #E9DFD2;
        border-radius:20px;
        padding:20px;
        margin:12px 0;
        animation:fadeUp .45s ease both;
    }

    .score-chip {
        display:inline-block;
        background:#F3E6D7;
        color:#8E452F;
        border-radius:999px;
        padding:7px 12px;
        font-weight:700;
        font-size:13px;
    }

    .good-chip {
        display:inline-block;
        background:#E5EFE5;
        color:#416747;
        border-radius:999px;
        padding:6px 10px;
        font-size:12px;
        font-weight:700;
    }

    .bad-chip {
        display:inline-block;
        background:#F7E8E2;
        color:#9A4B37;
        border-radius:999px;
        padding:6px 10px;
        font-size:12px;
        font-weight:700;
    }

    .review-card {
        background:#FFFDFA;
        border:1px solid #E9DFD2;
        border-radius:18px;
        padding:18px;
        margin:10px 0;
    }

    div.stButton > button,
    div.stFormSubmitButton > button {
        border-radius:999px;
        border:1px solid #A9553D;
        background:#A9553D;
        color:white;
        font-weight:600;
        padding:.55rem 1.15rem;
        transition:all .2s ease;
    }

    div.stButton > button:hover,
    div.stFormSubmitButton > button:hover {
        background:#8F432F;
        border-color:#8F432F;
        transform:translateY(-2px);
        box-shadow:0 8px 18px #A9553D35;
        color:white;
    }

    div[data-testid="stMetric"] {
        background:#FFFDFA;
        border:1px solid #E9DFD2;
        border-radius:16px;
        padding:14px;
    }

    div[data-testid="stMetricValue"] {
        color:#A9553D;
    }

    .stTextInput input,
    .stTextArea textarea,
    .stNumberInput input,
    .stSelectbox div[data-baseweb="select"] {
        background:#FFFDFA !important;
        border-radius:12px !important;
    }

    hr {
        border-color:#E6DCCF;
    }

    @keyframes fadeUp {
        from {
            opacity:0;
            transform:translateY(13px);
        }
        to {
            opacity:1;
            transform:translateY(0);
        }
    }

    @media (prefers-reduced-motion:reduce) {
        *,*::before,*::after {
            animation:none !important;
            transition:none !important;
            scroll-behavior:auto !important;
        }
    }
    </style>
    """, unsafe_allow_html=True)


# ==========================================================
# COMMON HELPERS
# ==========================================================

def _heading(kicker, title, subtitle=None):
    st.markdown(
        f"<div class='section-kicker'>{escape(str(kicker))}</div>"
        f"<div class='section-title'>{escape(str(title))}</div>",
        unsafe_allow_html=True
    )

    if subtitle:
        st.markdown(
            f"<div class='muted'>{escape(str(subtitle))}</div>",
            unsafe_allow_html=True
        )


def _money(value):
    try:
        return f"₹{float(value):,.0f}"
    except (TypeError, ValueError):
        return "Price on request"


def _safe(value):
    return escape(str(value or ""))


def _product_photo(product):
    url = product.get("image_url")

    if url:
        st.image(url, use_container_width=True)
    else:
        st.image(PHOTOS["pottery"], use_container_width=True)


def _artisan_label(db, artisan_id):
    if not artisan_id:
        return "Independent artisan"

    try:
        profile = db.get_artisan_by_id(artisan_id)

        if profile:
            name = profile.get("name") or "Artisan"
            location = profile.get("location")

            return f"{name}" + (f" · {location}" if location else "")

    except Exception:
        pass

    return "Artisan profile available on enquiry"


# ==========================================================
# HOME PAGE
# ==========================================================

def render_landing(db):
    st.markdown("""
    <div class='hero-wrap'>
      <div class='hero-pill'>✦ Thoughtfully made · Personally matched</div>
      <div class='eyebrow'>The art of finding the right maker</div>
      <h1>Good things are made by hand. Find the hands behind them.</h1>
      <p>
        Discover independent artisans, explore meaningful craft,
        and find the right maker for your next order with transparent,
        intelligent matching.
      </p>
    </div>
    """, unsafe_allow_html=True)

    st.write("")

    c1, c2, c3 = st.columns(3)

    stats = [
        (c1, "100", "point transparent matching"),
        (c2, "Made by hand", "artisan-led products"),
        (c3, "No account", "needed to shop"),
    ]

    for col, number, label in stats:
        col.markdown(
            f"<div class='stat-panel'>"
            f"<div class='big'>{number}</div>"
            f"<div class='small'>{label}</div>"
            f"</div>",
            unsafe_allow_html=True
        )

    st.write("")

    _heading(
        "Explore the traditions",
        "Craft with a story",
        "From everyday objects to heirloom pieces, discover the skill and care behind every craft."
    )

    crafts = [
        ("🏺", "Pottery & terracotta", "pottery"),
        ("🧶", "Handloom & textiles", "textiles"),
        ("🧺", "Bamboo & basketry", "basket"),
        ("🪵", "Wood craft", "wood"),
    ]

    cols = st.columns(4)

    for col, (icon, name, key) in zip(cols, crafts):
        col.markdown(
            f"<div class='craft-card'>"
            f"<img src='{PHOTOS[key]}'/>"
            f"<div class='craft-card-body'>"
            f"<b>{icon} {name}</b>"
            f"<div class='product-meta'>"
            f"Explore handmade work and skilled makers."
            f"</div></div></div>",
            unsafe_allow_html=True
        )

    st.write("")

    left, right = st.columns([1.15, 1])

    with left:
        _heading(
            "A better way to source",
            "The right fit matters.",
            "BuyerMatch compares product relevance, total order budget, "
            "production capacity, delivery time, craft preference and availability. "
            "Every recommendation comes with a clear score and reasons."
        )

        st.markdown("""
        - **Discover** products from independent makers.
        - **Compare** options against your actual requirements.
        - **Connect** directly with the artisan who fits your order.
        """)

    with right:
        st.markdown("""
        <div class='story-panel'>
            <div class='eyebrow'>Beyond the product</div>
            <h2>Every craft carries a little of its maker.</h2>
            <p>
                BuyerMatch brings the maker closer to the buyer —
                helping traditional skills find new opportunities,
                one thoughtful order at a time.
            </p>
            <div style='font-size:42px;margin-top:16px'>🧵 🏺 🪡</div>
        </div>
        """, unsafe_allow_html=True)

    if not db.is_configured:
        st.info("Connect your Supabase project to display live artisan listings.")


# ==========================================================
# EXPLORE PRODUCTS - SMART SEARCH INTEGRATED
# ==========================================================

def render_explore_products(db):
    _heading(
        "The marketplace",
        "Explore handmade products",
        "Search artisan products using intelligent product and craft matching."
    )

    if not db.is_configured:
        st.warning("Connect Supabase to load products.")
        return

    try:
        products = db.get_products() or []

    except Exception as exc:
        st.error(f"Could not load products: {exc}")
        return

    products = [
        p for p in products
        if p.get("artisan_id")
    ]

    if not products:
        st.info("No artisan products have been published yet.")
        return

    search_col, craft_col = st.columns([2, 1])

    query = search_col.text_input(
        "Smart product search",
        placeholder="Try clay pots, shawls, baskets…",
        key="explore_smart_query"
    )

    crafts = sorted({
        str(p.get("craft")).strip()
        for p in products
        if p.get("craft")
    })

    selected_craft = craft_col.selectbox(
        "Craft",
        ["All crafts"] + crafts,
        key="explore_craft_filter"
    )

    try:
        filtered = smart_search(
            products=products,
            query=query,
            craft=selected_craft,
            limit=max(30, len(products)),
            use_ai=True
        )

    except Exception as exc:
        st.error(f"Could not search products: {exc}")
        return

    st.caption(
        f"Showing {len(filtered)} relevant listing(s) "
        f"from {len(products)} artisan products."
    )

    if query.strip():
        st.caption(
            "Smart search uses product names, descriptions, craft terms "
            "and related keywords. Gemini assists ranking when configured."
        )

    if not filtered:
        st.info(
            "No relevant products found. "
            "Try another product name or craft."
        )
        return

    cols = st.columns(3)

    for index, product in enumerate(filtered):
        with cols[index % 3]:
            image = _safe(
                product.get("image_url") or PHOTOS["pottery"]
            )

            name = _safe(
                product.get("name") or "Untitled product"
            )

            craft = _safe(
                product.get("craft") or "Handcrafted"
            )

            description = _safe(
                product.get("description")
                or "Made with care by an independent artisan."
            )

            st.markdown(
                f"<div class='product-card'>"
                f"<img src='{image}'/>"
                f"<div class='section-kicker'>{craft}</div>"
                f"<h3>{name}</h3>"
                f"<div class='product-meta'>"
                f"{_money(product.get('price'))} per piece · "
                f"Capacity {_safe(product.get('capacity') or '—')} · "
                f"{_safe(product.get('delivery_days') or '—')} days"
                f"</div>"
                f"<p>{description[:145]}</p>"
                f"</div>",
                unsafe_allow_html=True
            )

            st.caption(
                _artisan_label(db, product.get("artisan_id"))
            )

            if query.strip() and "_search_score" in product:
                st.caption(
                    f"Search relevance: "
                    f"{product['_search_score']:.1f}/100"
                )

            with st.expander("Contact this artisan"):
                _enquiry_form(
                    db,
                    product,
                    f"explore_{product.get('id')}"
                )


# ==========================================================
# FIND MATCHES
# ==========================================================

def render_buyer_dashboard(db):
    _heading(
        "Smart matching",
        "Tell us what you need",
        "Your total budget is compared against the full order value — not just the unit price."
    )

    with st.form("buyer_match_form", clear_on_submit=False):
        product = st.text_input(
            "What are you looking for?",
            placeholder="e.g. clay pots"
        )

        description = st.text_area(
            "A few more details (optional)",
            placeholder="Size, material, finish, colours or intended use…",
            height=85
        )

        a, b = st.columns(2)

        budget = a.number_input(
            "Total budget (₹)",
            min_value=1.0,
            value=300000.0,
            step=1000.0
        )

        quantity = b.number_input(
            "Quantity",
            min_value=1,
            value=75,
            step=1
        )

        c, d = st.columns(2)

        craft = c.selectbox(
            "Preferred craft",
            [
                "Any Traditional Craft",
                "Pottery",
                "Wood carving",
                "Handloom",
                "Textiles",
                "Metal craft",
                "Stone carving",
                "Bamboo craft",
                "Terracotta",
                "Other",
            ]
        )

        days = d.number_input(
            "Latest acceptable delivery (days)",
            min_value=1,
            value=14,
            step=1
        )

        submitted = st.form_submit_button(
            "✦ Find my best artisan matches",
            type="primary",
            use_container_width=True
        )

    if submitted:
        if not product.strip():
            st.error("Enter the product you are looking for.")
            return

        if not db.is_configured:
            st.error(
                "Supabase is not configured. "
                "Add your project URL and publishable key to .env."
            )
            return

        request = {
            "product": product.strip(),
            "description": description.strip(),
            "budget": float(budget),
            "quantity": int(quantity),
            "preferred_craft": craft,
            "max_delivery_days": int(days),
        }

        try:
            listings = db.get_products() or []
            results = match_products(listings, request)

            st.session_state.buyer_request = request
            st.session_state.match_results = results

            st.success(
                f"Compared {len(listings)} product listing(s). "
                "Open Matching results from the main navigation."
            )

            st.toast("Your artisan matches are ready.", icon="✨")

        except Exception as exc:
            st.error(f"Could not calculate matches: {exc}")


# ==========================================================
# BUYER ENQUIRY FORM
# ==========================================================

def _enquiry_form(db, product, key_suffix):
    if not product.get("id") or not product.get("artisan_id"):
        st.info(
            "This listing is missing the details needed for a direct enquiry."
        )
        return

    with st.form(f"enquiry_{key_suffix}"):
        buyer_name = st.text_input(
            "Your name",
            key=f"buyer_name_{key_suffix}"
        )

        buyer_email = st.text_input(
            "Your email",
            key=f"buyer_email_{key_suffix}"
        )

        message = st.text_area(
            "Message to the artisan",
            placeholder="Tell the artisan about your requirement…",
            key=f"buyer_message_{key_suffix}"
        )

        send = st.form_submit_button(
            "Send enquiry",
            type="primary",
            use_container_width=True
        )

    if send:
        if (
            not buyer_name.strip()
            or not buyer_email.strip()
            or "@" not in buyer_email
            or "." not in buyer_email.split("@")[-1]
        ):
            st.error("Enter your name and a valid email address.")

        elif not message.strip():
            st.error(
                "Add a short message so the artisan understands your request."
            )

        else:
            try:
                db.create_buyer_enquiry(
                    product["id"],
                    product["artisan_id"],
                    buyer_name.strip(),
                    buyer_email.strip(),
                    message.strip()
                )

                st.success(
                    "Enquiry sent. The artisan can view it in their studio."
                )

                st.toast("Your enquiry has been sent.", icon="📨")

            except Exception as exc:
                st.error(f"Could not send enquiry: {exc}")


# ==========================================================
# SCORE BREAKDOWN
# ==========================================================

def _score_breakdown(item):
    breakdown = item.get("breakdown") or {}
    maximums = item.get("maximum_points") or {}
    details = item.get("breakdown_details") or {}

    default_weights = {
        "product_relevance": 30,
        "budget": 25,
        "capacity": 15,
        "delivery": 15,
        "craft": 10,
        "availability": 5,
    }

    def normalise_key(value):
        return str(value).lower().replace(" ", "_").replace("-", "_")

    rows = []

    for criterion, points in breakdown.items():
        key = normalise_key(criterion)

        maximum = maximums.get(criterion)

        if maximum is None:
            maximum = maximums.get(key)

        if maximum is None:
            maximum = default_weights.get(key)

        detail = details.get(criterion) or details.get(key)

        if isinstance(detail, dict):
            if maximum is None:
                maximum = detail.get("maximum")

            if maximum is None:
                maximum = detail.get("max")

        if isinstance(points, dict):
            if maximum is None:
                maximum = points.get("maximum", points.get("max"))

            points = points.get("earned", points.get("score", 0))

        rows.append({
            "Criterion": str(criterion).replace("_", " ").title(),
            "Points earned": points,
            "Maximum points": maximum if maximum is not None else "—",
            "Score": (
                f"{points} / {maximum}"
                if maximum is not None else str(points)
            ),
        })

    if rows:
        st.dataframe(
            pd.DataFrame(rows),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No individual score breakdown is available.")


# ==========================================================
# MATCHING RESULTS
# ==========================================================

def render_matching_results(db):
    _heading(
        "Your shortlist",
        "Matching results",
        "Ranked from best fit down, with the reasons behind every recommendation."
    )

    results = st.session_state.get("match_results")
    request = st.session_state.get("buyer_request")

    if results is None or request is None:
        st.info(
            "Submit your requirements under Find matches "
            "to see your ranked artisan shortlist."
        )
        return

    st.markdown(
        f"**{request['product']}** · "
        f"{request['quantity']} pieces · "
        f"{_money(request['budget'])} total budget · "
        f"within {request['max_delivery_days']} days"
    )

    eligible = [r for r in results if r.get("eligible")]
    other = [r for r in results if not r.get("eligible")]

    a, b = st.columns(2)
    a.metric("Fully eligible", len(eligible))
    b.metric("Listings compared", len(results))

    if not eligible:
        st.warning(
            "No listing meets every requirement yet. "
            "You can review relevant alternatives and contact an artisan."
        )

    if not results:
        st.info("No relevant artisan listings were found.")
        return

    for heading, group in [
        ("Best-fit matches", eligible),
        ("Other relevant listings", other),
    ]:
        if not group:
            continue

        _heading("Recommended options", heading)

        for rank, item in enumerate(group, 1):
            p = item["product"]

            with st.container(border=True):
                img_col, details_col, score_col = st.columns(
                    [1, 2.5, 1]
                )

                with img_col:
                    _product_photo(p)

                with details_col:
                    st.markdown(
                        f"### {rank}. {p.get('name') or 'Untitled product'}"
                    )

                    st.caption(
                        f"{p.get('craft') or 'Craft not specified'} · "
                        f"{_artisan_label(db, p.get('artisan_id'))}"
                    )

                    st.write(
                        p.get("description")
                        or "No product description provided."
                    )

                    st.write(
                        f"**Estimated order total:** "
                        f"{_money(item.get('total_cost'))}"
                    )

                    st.caption(
                        f"Unit price: {_money(p.get('price'))} · "
                        f"Capacity: {p.get('capacity') or 'Unknown'} · "
                        f"Delivery: {p.get('delivery_days') or 'Unknown'} days"
                    )

                    if item.get("eligible"):
                        st.markdown(
                            "<span class='good-chip'>"
                            "Meets all requirements</span>",
                            unsafe_allow_html=True
                        )

                    else:
                        st.markdown(
                            "<span class='bad-chip'>"
                            "Some requirements need review</span>",
                            unsafe_allow_html=True
                        )

                with score_col:
                    st.markdown(
                        f"<div class='score-chip'>"
                        f"✦ {float(item.get('score', 0)):.1f}/100"
                        f"</div>",
                        unsafe_allow_html=True
                    )

                with st.expander(
                    "Why this match? See score and details"
                ):
                    st.markdown("**Individual scoring breakdown**")

                    _score_breakdown(item)

                    if item.get("reasons"):
                        st.markdown("**What fits**")

                        for reason in item["reasons"]:
                            st.write(f"✓ {reason}")

                    if item.get("blockers"):
                        st.markdown("**Things to confirm**")

                        for reason in item["blockers"]:
                            st.write(f"• {reason}")

                with st.expander("✉️ Contact this artisan"):
                    _enquiry_form(
                        db,
                        p,
                        f"match_{p.get('id')}_{rank}"
                    )


# ==========================================================
# COMMUNITY REVIEWS
# ==========================================================

def render_public_reviews(db):
    _heading(
        "Community voices",
        "Reviews from buyers",
        "Public feedback helps buyers make more informed choices. "
        "These reviews are not identity-verified purchases."
    )

    if not db.is_configured:
        st.info("Connect Supabase to display reviews.")
        return

    try:
        reviews = db.get_public_reviews() or []
        products = db.get_products() or []

    except Exception as exc:
        st.error(f"Could not load reviews: {exc}")
        return

    product_map = {
        str(p.get("id")): p.get("name", "Product")
        for p in products
    }

    if not reviews:
        st.info(
            "No reviews have been shared yet. "
            "Be the first to leave thoughtful feedback."
        )

    else:
        ratings = [
            int(r.get("rating") or 0)
            for r in reviews
            if r.get("rating") is not None
        ]

        if ratings:
            average = sum(ratings) / len(ratings)

            c1, c2 = st.columns(2)
            c1.metric("Community rating", f"{average:.1f} / 5")
            c2.metric("Reviews shared", len(ratings))

        for review in reviews:
            rating = max(
                0, min(5, int(review.get("rating") or 0))
            )

            stars = "★" * rating + "☆" * (5 - rating)

            product_name = product_map.get(
                str(review.get("product_id")),
                "Handcrafted product"
            )

            st.markdown(
                f"<div class='review-card'>"
                f"<div style='color:#C49A55;font-size:18px'>{stars}</div>"
                f"<b>{_safe(review.get('reviewer_name') or 'Buyer')}</b>"
                f"<div class='product-meta'>{_safe(product_name)}</div>"
                f"<p>{_safe(review.get('review_text'))}</p>"
                f"<div class='product-meta'>"
                f"Community feedback · "
                f"{_safe(str(review.get('created_at') or '')[:10])}"
                f"</div></div>",
                unsafe_allow_html=True
            )

    st.divider()

    _heading(
        "Share your experience",
        "Leave a review",
        "Choose a product and leave respectful, useful feedback."
    )

    options = {
        f"{p.get('name', 'Product')} · "
        f"{_artisan_label(db, p.get('artisan_id'))} · "
        f"ID {p.get('id')}": p
        for p in products
        if p.get("id") and p.get("artisan_id")
    }

    if not options:
        st.info("There are no reviewable product listings yet.")
        return

    with st.form("public_review_form"):
        chosen = st.selectbox("Product", list(options.keys()))
        name = st.text_input("Your name")

        rating = st.select_slider(
            "Your rating",
            options=[1, 2, 3, 4, 5],
            value=5,
            format_func=lambda x: "★" * x
        )

        body = st.text_area("Your feedback")

        send = st.form_submit_button(
            "Publish review",
            type="primary"
        )

    if send:
        p = options[chosen]

        if not name.strip() or not body.strip():
            st.error("Enter your name and review.")

        elif len(body.strip()) < 5:
            st.error(
                "Please write a little more so your feedback is useful."
            )

        else:
            try:
                db.create_review(
                    p["id"],
                    p["artisan_id"],
                    name.strip(),
                    rating,
                    body.strip()
                )

                st.success("Thank you. Your review has been published.")
                st.rerun()

            except Exception as exc:
                st.error(f"Could not publish review: {exc}")


# ==========================================================
# ARTISAN ACCESS
# ==========================================================

def render_artisan_access():
    st.markdown("""
    <div class='hero-wrap'>
        <div class='eyebrow'>For independent makers</div>
        <h1>Your craft deserves to be discovered.</h1>
        <p>
            Sign in or create an artisan account to publish products,
            manage enquiries and hear from buyers.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.info(
        "Artisan accounts are the only accounts on BuyerMatch. "
        "Buyers can use the marketplace without signing in."
    )


# ==========================================================
# ARTISAN DASHBOARD - NOTIFICATIONS REMOVED
# ==========================================================

def render_artisan_dashboard(db, user):
    _heading(
        "Your workspace",
        "Welcome to your artisan studio",
        "Keep your craft profile up to date and manage your shop from one place."
    )

    if not user:
        render_artisan_access()
        return

    uid = str(user.id)

    try:
        profile = db.get_my_artisan_profile(uid)
        products = db.get_my_products(uid) or []
        enquiries = db.get_artisan_enquiries(uid) or []
        reviews = db.get_public_reviews(uid) or []

    except Exception as exc:
        st.error(f"Could not load your artisan workspace: {exc}")
        return

    average = (
        sum(int(r.get("rating") or 0) for r in reviews)
        / len(reviews)
        if reviews else 0
    )

    cols = st.columns(3)

    stats = [
        (cols[0], len(products), "Live products"),
        (cols[1], len(enquiries), "Buyer enquiries"),
        (
            cols[2],
            f"{average:.1f} ★" if reviews else "—",
            "Average rating"
        ),
    ]

    for col, value, label in stats:
        col.markdown(
            f"<div class='stat-panel'>"
            f"<div class='big'>{value}</div>"
            f"<div class='small'>{label}</div>"
            f"</div>",
            unsafe_allow_html=True
        )

    st.write("")

    _heading(
        "Your story",
        "Artisan profile",
        "Tell buyers who you are, where you work and what makes your craft special."
    )

    with st.form("artisan_profile_form"):
        name = st.text_input(
            "Your name / studio name",
            value=(profile or {}).get("name", "") or ""
        )

        contact = st.text_input(
            "Contact details",
            value=(profile or {}).get("contact_details", "") or ""
        )

        location = st.text_input(
            "Location",
            value=(profile or {}).get("location", "") or ""
        )

        bio = st.text_area(
            "Your craft story",
            value=(profile or {}).get("profile", "") or "",
            height=110
        )

        save = st.form_submit_button(
            "Save artisan profile",
            type="primary"
        )

    if save:
        if not name.strip():
            st.error("Add your name or studio name.")

        else:
            try:
                db.create_or_update_my_profile(
                    uid,
                    name.strip(),
                    contact.strip(),
                    location.strip(),
                    bio.strip()
                )

                st.success("Your profile has been saved.")
                st.toast("Profile updated", icon="✨")
                st.rerun()

            except Exception as exc:
                st.error(f"Could not save profile: {exc}")

    st.divider()

    _heading("Your shop", "Recently listed products")

    if products:
        for product in products[:4]:
            c1, c2 = st.columns([1, 4])

            with c1:
                _product_photo(product)

            with c2:
                st.markdown(
                    f"**{product.get('name')}** · "
                    f"{_money(product.get('price'))}"
                )

                st.caption(
                    f"{product.get('craft') or 'Craft not specified'} · "
                    f"Capacity {product.get('capacity')} · "
                    f"{product.get('delivery_days')} days · "
                    f"{'Available' if product.get('availability') else 'Unavailable'}"
                )

    else:
        st.info(
            "You have not listed a product yet. "
            "Open Manage products to publish your first listing."
        )


# ==========================================================
# PRODUCT MANAGEMENT
# ==========================================================

def render_product_management(db, user):
    _heading(
        "Your catalogue",
        "Manage products",
        "Publish clear, accurate listings so buyers can find the right fit."
    )

    if not user:
        st.info("Sign in with your artisan account to manage products.")
        return

    artisan_id = str(user.id)

    with st.form("new_product_form", clear_on_submit=True):
        name = st.text_input("Product name")
        description = st.text_area("Description", height=90)

        a, b = st.columns(2)

        price = a.number_input(
            "Unit price (₹)",
            min_value=0.0,
            value=0.0,
            step=10.0
        )

        capacity = b.number_input(
            "Production capacity",
            min_value=0,
            value=0,
            step=1
        )

        c, d = st.columns(2)

        delivery = c.number_input(
            "Delivery time (days)",
            min_value=0,
            value=0,
            step=1
        )

        craft = d.text_input(
            "Craft",
            placeholder="e.g. Pottery"
        )

        available = st.checkbox(
            "Currently available",
            value=True
        )

        photo = st.file_uploader(
            "Product photo (JPG, PNG or WEBP · max 5 MB)",
            type=["jpg", "jpeg", "png", "webp"]
        )

        submit = st.form_submit_button(
            "＋ Publish product",
            type="primary",
            use_container_width=True
        )

    if submit:
        if not name.strip():
            st.error("Product name is required.")

        elif price <= 0:
            st.error("Enter a unit price greater than zero.")

        elif capacity <= 0:
            st.error("Production capacity must be greater than zero.")

        elif delivery <= 0:
            st.error("Delivery time must be greater than zero.")

        else:
            image_url = None

            try:
                if photo:
                    if photo.size > 5 * 1024 * 1024:
                        st.error("The image must be smaller than 5 MB.")
                        return

                    image_url = db.upload_product_image(
                        artisan_id,
                        photo
                    )

                db.create_product(
                    artisan_id,
                    {
                        "name": name.strip(),
                        "description": description.strip() or None,
                        "price": float(price),
                        "capacity": int(capacity),
                        "delivery_days": int(delivery),
                        "availability": bool(available),
                        "craft": craft.strip() or None,
                        "image_url": image_url,
                    }
                )

                st.success("Your product is now published.")
                st.toast("Product published", icon="🧵")
                st.rerun()

            except Exception as exc:
                if image_url:
                    try:
                        db.delete_product_image(artisan_id, image_url)
                    except Exception:
                        pass

                st.error(f"Could not publish product: {exc}")

    st.divider()

    _heading("Your listings", "Published products")

    try:
        products = db.get_my_products(artisan_id) or []

    except Exception as exc:
        st.error(f"Could not load your products: {exc}")
        return

    if not products:
        st.info("No products yet. Add your first listing above.")
        return

    for product in products:
        with st.container(border=True):
            c1, c2 = st.columns([1, 3])

            with c1:
                _product_photo(product)

            with c2:
                st.markdown(
                    f"### {product.get('name')} · "
                    f"{_money(product.get('price'))}"
                )

                st.caption(
                    f"{product.get('craft') or 'Craft not specified'} · "
                    f"Capacity {product.get('capacity')} · "
                    f"Delivery {product.get('delivery_days')} days"
                )

                st.write(
                    product.get("description") or "No description"
                )

                with st.expander("Edit listing"):
                    with st.form(f"edit_product_{product['id']}"):
                        new_name = st.text_input(
                            "Product name",
                            value=product.get("name") or ""
                        )

                        new_desc = st.text_area(
                            "Description",
                            value=product.get("description") or ""
                        )

                        x, y = st.columns(2)

                        new_price = x.number_input(
                            "Unit price (₹)",
                            min_value=0.0,
                            value=float(product.get("price") or 0),
                            key=f"price_{product['id']}"
                        )

                        new_capacity = y.number_input(
                            "Capacity",
                            min_value=0,
                            value=int(product.get("capacity") or 0),
                            key=f"cap_{product['id']}"
                        )

                        z, w = st.columns(2)

                        new_days = z.number_input(
                            "Delivery days",
                            min_value=0,
                            value=int(product.get("delivery_days") or 0),
                            key=f"days_{product['id']}"
                        )

                        new_craft = w.text_input(
                            "Craft",
                            value=product.get("craft") or "",
                            key=f"craft_{product['id']}"
                        )

                        new_available = st.checkbox(
                            "Available",
                            value=bool(product.get("availability")),
                            key=f"avail_{product['id']}"
                        )

                        update = st.form_submit_button(
                            "Save changes"
                        )

                    if update:
                        if not new_name.strip():
                            st.error("Product name is required.")

                        elif (
                            new_price <= 0
                            or new_capacity <= 0
                            or new_days <= 0
                        ):
                            st.error(
                                "Price, capacity and delivery days "
                                "must be greater than zero."
                            )

                        else:
                            try:
                                db.update_product(
                                    product["id"],
                                    artisan_id,
                                    {
                                        "name": new_name.strip(),
                                        "description": new_desc.strip() or None,
                                        "price": float(new_price),
                                        "capacity": int(new_capacity),
                                        "delivery_days": int(new_days),
                                        "craft": new_craft.strip() or None,
                                        "availability": bool(new_available),
                                    }
                                )

                                st.success("Listing updated.")
                                st.rerun()

                            except Exception as exc:
                                st.error(
                                    f"Could not update listing: {exc}"
                                )

                if st.button(
                    "Delete product",
                    key=f"delete_product_{product['id']}"
                ):
                    try:
                        db.delete_product(
                            product["id"],
                            artisan_id
                        )

                        if product.get("image_url"):
                            try:
                                db.delete_product_image(
                                    artisan_id,
                                    product["image_url"]
                                )
                            except Exception:
                                pass

                        st.success("Product deleted.")
                        st.rerun()

                    except Exception as exc:
                        st.error(f"Could not delete product: {exc}")


# ==========================================================
# ARTISAN ENQUIRIES
# ==========================================================

def render_enquiries(db, user):
    _heading(
        "Buyer messages",
        "Your enquiries",
        "View buyer requirements and manage enquiry statuses."
    )

    if not user:
        st.info("Sign in to view enquiries.")
        return

    try:
        enquiries = db.get_artisan_enquiries(str(user.id)) or []

    except Exception as exc:
        st.error(f"Could not load enquiries: {exc}")
        return

    if not enquiries:
        st.info(
            "No enquiries yet. When a buyer contacts you, "
            "their message will appear here."
        )
        return

    for item in enquiries:
        with st.container(border=True):
            st.markdown(
                f"### ✉️ {item.get('buyer_name') or 'Buyer'}"
            )

            st.caption(
                f"{item.get('buyer_email')} · "
                f"{str(item.get('created_at') or '')[:16]}"
            )

            st.write(item.get("message") or "")

            current_status = item.get("status") or "New"

            st.markdown(f"**Status:** {current_status}")

            statuses = [
                "New",
                "Contacted",
                "Accepted",
                "Declined",
                "Completed"
            ]

            if current_status not in statuses:
                statuses.insert(0, current_status)

            with st.form(f"status_form_{item['id']}"):
                status = st.selectbox(
                    "Update status",
                    statuses,
                    index=statuses.index(current_status),
                    key=f"status_{item['id']}"
                )

                save = st.form_submit_button(
                    "Update enquiry"
                )

            if save:
                try:
                    db.update_enquiry_status(
                        item["id"],
                        str(user.id),
                        status
                    )

                    st.success("Enquiry status updated.")
                    st.rerun()

                except Exception as exc:
                    st.error(f"Could not update status: {exc}")


# ==========================================================
# ARTISAN REVIEWS
# ==========================================================

def render_artisan_reviews(db, user):
    _heading(
        "Buyer feedback",
        "Customer reviews",
        "See what buyers have shared about your products. "
        "Reviews are public community feedback, not verified-purchase ratings."
    )

    if not user:
        st.info("Sign in to view your reviews.")
        return

    try:
        reviews = db.get_public_reviews(str(user.id)) or []
        products = db.get_my_products(str(user.id)) or []

    except Exception as exc:
        st.error(f"Could not load reviews: {exc}")
        return

    if not reviews:
        st.info(
            "No reviews yet. They will appear here when buyers share feedback."
        )
        return

    product_map = {
        str(p.get("id")): p.get("name", "Product")
        for p in products
    }

    average = (
        sum(int(r.get("rating") or 0) for r in reviews)
        / len(reviews)
    )

    c1, c2 = st.columns(2)

    c1.metric("Average rating", f"{average:.1f} / 5")
    c2.metric("Total reviews", len(reviews))

    for review in reviews:
        rating = max(
            0, min(5, int(review.get("rating") or 0))
        )

        stars = "★" * rating + "☆" * (5 - rating)

        product_name = product_map.get(
            str(review.get("product_id")),
            "Product"
        )

        st.markdown(
            f"<div class='review-card'>"
            f"<div style='color:#C49A55;font-size:18px'>{stars}</div>"
            f"<b>{_safe(review.get('reviewer_name') or 'Buyer')}</b>"
            f"<div class='product-meta'>{_safe(product_name)}</div>"
            f"<p>{_safe(review.get('review_text'))}</p>"
            f"<div class='product-meta'>"
            f"{_safe(str(review.get('created_at') or '')[:10])}"
            f"</div></div>",
            unsafe_allow_html=True
        )
