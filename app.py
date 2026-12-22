
import streamlit as st

from backend.database import Database
from backend.ui import (
    inject_styles,
    render_landing,
    render_explore_products,
    render_buyer_dashboard,
    render_matching_results,
    render_public_reviews,
    render_artisan_dashboard,
    render_product_management,
    render_enquiries,
    render_artisan_reviews,
    render_artisan_access,
)


# ==========================================================
# BUYERMATCH - MAIN APPLICATION
# ==========================================================

st.set_page_config(
    page_title="BuyerMatch | Crafted Connections",
    page_icon="🧵",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_styles()


# ----------------------------------------------------------
# SESSION STATE
# ----------------------------------------------------------

defaults = {
    "auth_session": None,
    "match_results": None,
    "buyer_request": None,
    "role_mode": "Buyer marketplace",
    "buyer_page": "Home",
    "artisan_page": "Dashboard",
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ----------------------------------------------------------
# DATABASE
# ----------------------------------------------------------

db = Database()

saved_session = st.session_state.auth_session

if (
    saved_session
    and getattr(saved_session, "access_token", None)
    and db.is_configured
):
    try:
        db.set_access_token(saved_session.access_token)
    except Exception:
        st.session_state.auth_session = None
        st.warning("Your artisan session expired. Please sign in again.")


def current_user():
    session = st.session_state.auth_session
    return getattr(session, "user", None) if session else None


# ----------------------------------------------------------
# BUYER NAVIGATION
# ----------------------------------------------------------

BUYER_PAGES = [
    ("Home", "🏠"),
    ("Explore products", "🛍️"),
    ("Find matches", "✨"),
    ("Matching results", "🎯"),
    ("Community reviews", "⭐"),
]


def render_buyer_navigation():

    st.markdown(
        """
        <div class="bm-main-brand">
            <div class="bm-brand-icon">🧵</div>
            <div>
                <div class="bm-brand-name">BuyerMatch</div>
                <div class="bm-brand-tagline">
                    CRAFTED CONNECTIONS · DISCOVER · MATCH · CONNECT
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="bm-navigation-intro">
            Discover handmade products, find the right artisans,
            and build meaningful connections.
        </div>
        """,
        unsafe_allow_html=True,
    )

    columns = st.columns(5, gap="small")

    for index, (page_name, emoji) in enumerate(BUYER_PAGES):

        with columns[index]:

            selected = st.session_state.buyer_page == page_name

            if st.button(
                f"{emoji}  {page_name}",
                key=f"buyer_nav_{index}",
                use_container_width=True,
                type="primary" if selected else "secondary",
            ):

                st.session_state.buyer_page = page_name
                st.rerun()

    st.markdown("---")


# ----------------------------------------------------------
# BRAND STYLING
# ----------------------------------------------------------

st.markdown(
    """
    <style>
    .bm-main-brand {
        display: flex;
        align-items: center;
        gap: 14px;
        padding: 8px 0 12px 0;
    }

    .bm-brand-icon {
        width: 52px;
        height: 52px;
        display: flex;
        justify-content: center;
        align-items: center;
        border-radius: 15px;
        background: #f1e5d8;
        font-size: 27px;
    }

    .bm-brand-name {
        font-family: Georgia, serif;
        font-size: 30px;
        font-weight: 700;
        color: #70452e;
        line-height: 1.2;
    }

    .bm-brand-tagline {
        font-size: 10px;
        letter-spacing: 2px;
        color: #92745f;
        margin-top: 4px;
    }

    .bm-navigation-intro {
        color: #75685e;
        font-size: 14px;
        margin: 4px 0 16px 0;
    }

    div.stButton > button {
        min-height: 46px;
        border-radius: 10px;
        font-size: 13px;
        font-weight: 600;
    }

    @media (max-width: 750px) {
        .bm-brand-name {
            font-size: 25px;
        }

        .bm-brand-tagline {
            font-size: 8px;
            letter-spacing: 1px;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ----------------------------------------------------------
# SIDEBAR
# ----------------------------------------------------------

with st.sidebar:

    st.markdown(
        """
        <div class="sidebar-brand">
            <span class="brand-mark">🧵</span>
            <div>
                <b>BuyerMatch</b>
                <small>Crafted connections</small>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="sidebar-note">
            A thoughtful marketplace connecting people
            with India's skilled makers.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()

    role_options = [
        "Buyer marketplace",
        "Artisan studio",
    ]

    selected_role = st.radio(
        "Choose your space",
        role_options,
        index=role_options.index(st.session_state.role_mode),
        format_func=lambda value: (
            "🛍️  Buyer marketplace"
            if value == "Buyer marketplace"
            else "🪡  Artisan studio"
        ),
    )

    if selected_role != st.session_state.role_mode:
        st.session_state.role_mode = selected_role
        st.rerun()

    user = current_user()

    # ------------------------------------------------------
    # ARTISAN STUDIO
    # ------------------------------------------------------

    if st.session_state.role_mode == "Artisan studio":

        if user:

            st.success(
                f"Signed in as {getattr(user, 'email', 'artisan')}"
            )

            if st.button(
                "Sign out",
                use_container_width=True,
            ):

                try:
                    db.sign_out()
                except Exception:
                    pass

                st.session_state.auth_session = None
                st.session_state.artisan_page = "Dashboard"
                st.rerun()

            artisan_pages = [
                "Dashboard",
                "Manage products",
                "Buyer enquiries",
                "Customer reviews",
            ]

            st.divider()
            st.markdown("### Artisan navigation")

            selected_artisan_page = st.radio(
                "Artisan pages",
                artisan_pages,
                index=artisan_pages.index(
                    st.session_state.artisan_page
                ) if st.session_state.artisan_page in artisan_pages else 0,
                label_visibility="collapsed",
            )

            st.session_state.artisan_page = selected_artisan_page

        else:

            st.markdown("### Artisan account")

            with st.expander("Sign in", expanded=True):

                login_email = st.text_input(
                    "Email",
                    key="artisan_login_email",
                )

                login_password = st.text_input(
                    "Password",
                    type="password",
                    key="artisan_login_password",
                )

                if st.button(
                    "Sign in to artisan studio",
                    type="primary",
                    use_container_width=True,
                ):

                    if not login_email.strip() or not login_password:
                        st.error("Enter your email and password.")

                    else:

                        try:
                            session = db.sign_in(
                                login_email.strip(),
                                login_password,
                            )

                            st.session_state.auth_session = session
                            st.session_state.artisan_page = "Dashboard"

                            st.success("Signed in successfully.")
                            st.rerun()

                        except Exception as exc:
                            st.error(f"Sign-in failed: {exc}")

            with st.expander("Create artisan account"):

                signup_email = st.text_input(
                    "Email address",
                    key="artisan_signup_email",
                )

                signup_password = st.text_input(
                    "Create password",
                    type="password",
                    key="artisan_signup_password",
                )

                signup_confirm = st.text_input(
                    "Confirm password",
                    type="password",
                    key="artisan_signup_confirm",
                )

                if st.button(
                    "Create artisan account",
                    use_container_width=True,
                ):

                    if not signup_email.strip() or not signup_password:
                        st.error("Enter an email and password.")

                    elif signup_password != signup_confirm:
                        st.error("The passwords do not match.")

                    elif len(signup_password) < 6:
                        st.error("Use at least 6 characters.")

                    else:

                        try:
                            response = db.sign_up(
                                signup_email.strip(),
                                signup_password,
                            )

                            session = getattr(response, "session", None)

                            if session:

                                st.session_state.auth_session = session
                                st.session_state.artisan_page = "Dashboard"

                                st.success("Your artisan account is ready.")
                                st.rerun()

                            else:

                                st.success(
                                    "Account created. Check your email "
                                    "to confirm it, then sign in."
                                )

                        except Exception as exc:
                            st.error(f"Could not create account: {exc}")

    else:

        st.caption(
            "Browse products and contact artisans "
            "without creating an account."
        )

    st.divider()
    st.caption("Made with care · BuyerMatch")


# ----------------------------------------------------------
# BUYER MARKETPLACE
# ----------------------------------------------------------

if st.session_state.role_mode == "Buyer marketplace":

    render_buyer_navigation()

    selected_page = st.session_state.buyer_page

    if selected_page == "Home":
        render_landing(db)

    elif selected_page == "Explore products":
        render_explore_products(db)

    elif selected_page == "Find matches":
        render_buyer_dashboard(db)

    elif selected_page == "Matching results":
        render_matching_results(db)

    elif selected_page == "Community reviews":
        render_public_reviews(db)


# ----------------------------------------------------------
# ARTISAN STUDIO
# ----------------------------------------------------------

else:

    user = current_user()

    if not user:

        render_artisan_access()

    else:

        selected_page = st.session_state.artisan_page

        if selected_page == "Dashboard":
            render_artisan_dashboard(db, user)

        elif selected_page == "Manage products":
            render_product_management(db, user)

        elif selected_page == "Buyer enquiries":
            render_enquiries(db, user)

        elif selected_page == "Customer reviews":
            render_artisan_reviews(db, user)
