
import os
import uuid
from urllib.parse import urlparse

from dotenv import load_dotenv
from supabase import create_client

load_dotenv()

BUCKET_NAME = "product-images"
MAX_IMAGE_SIZE = 5 * 1024 * 1024


class Database:
    """Supabase access layer using authenticated user sessions and RLS."""

    def __init__(self):
        self.url = os.getenv("SUPABASE_URL", "").strip()
        self.key = os.getenv("SUPABASE_ANON_KEY", "").strip()
        self.client = (
            create_client(self.url, self.key)
            if self.url and self.key
            else None
        )
        self.access_token = None

    @property
    def is_configured(self):
        return self.client is not None

    def _require_client(self):
        if not self.client:
            raise RuntimeError(
                "Supabase is not configured. Add SUPABASE_URL "
                "and SUPABASE_ANON_KEY to your .env file."
            )

    # ------------------------------------------------------
    # AUTHENTICATION
    # ------------------------------------------------------

    def sign_in(self, email, password):
        self._require_client()

        if not email or not password:
            raise ValueError("Enter both email and password.")

        response = self.client.auth.sign_in_with_password({
            "email": email,
            "password": password,
        })

        session = response.session

        if session and getattr(session, "access_token", None):
            self.set_access_token(session.access_token)

        return session

    def sign_up(self, email, password):
        self._require_client()

        if not email or not password:
            raise ValueError("Enter both email and password.")

        response = self.client.auth.sign_up({
            "email": email,
            "password": password,
        })

        session = getattr(response, "session", None)

        if session and getattr(session, "access_token", None):
            self.set_access_token(session.access_token)

        return response

    def sign_out(self):
        self._require_client()
        self.client.auth.sign_out()
        self.access_token = None

    def set_access_token(self, access_token):
        self._require_client()
        self.access_token = access_token
        self.client.postgrest.auth(access_token)

    def get_authenticated_user_id(self):
        self._require_client()

        if not self.access_token:
            raise RuntimeError("Sign in again to continue.")

        response = self.client.auth.get_user(self.access_token)
        user = getattr(response, "user", None)

        if not user:
            raise RuntimeError(
                "Could not verify the signed-in artisan account."
            )

        self.client.postgrest.auth(self.access_token)
        return str(user.id)

    def _verify_artisan(self, artisan_id):
        actual_id = self.get_authenticated_user_id()

        if str(artisan_id) != actual_id:
            raise PermissionError(
                "You can only manage records belonging "
                "to your signed-in artisan account."
            )

        return actual_id

    # ------------------------------------------------------
    # PRODUCTS
    # ------------------------------------------------------

    def get_products(self):
        self._require_client()

        response = (
            self.client.table("products")
            .select("*")
            .order("id", desc=True)
            .execute()
        )

        return response.data or []

    def get_my_products(self, artisan_id):
        self._require_client()
        self._verify_artisan(artisan_id)

        response = (
            self.client.table("products")
            .select("*")
            .eq("artisan_id", str(artisan_id))
            .order("id", desc=True)
            .execute()
        )

        return response.data or []

    def create_product(self, artisan_id, values):
        self._require_client()
        self._verify_artisan(artisan_id)

        payload = dict(values)
        payload["artisan_id"] = str(artisan_id)

        return (
            self.client.table("products")
            .insert(payload)
            .execute()
            .data
        )

    def update_product(self, product_id, artisan_id, values):
        self._require_client()
        self._verify_artisan(artisan_id)

        return (
            self.client.table("products")
            .update(dict(values))
            .eq("id", int(product_id))
            .eq("artisan_id", str(artisan_id))
            .execute()
            .data
        )

    def delete_product(self, product_id, artisan_id):
        self._require_client()
        self._verify_artisan(artisan_id)

        return (
            self.client.table("products")
            .delete()
            .eq("id", int(product_id))
            .eq("artisan_id", str(artisan_id))
            .execute()
            .data
        )

    # ------------------------------------------------------
    # PRODUCT IMAGE STORAGE
    # ------------------------------------------------------

    def upload_product_image(self, artisan_id, uploaded_file):
        self._require_client()
        user_id = self._verify_artisan(artisan_id)

        if not uploaded_file:
            return None

        content = uploaded_file.getvalue()

        if len(content) > MAX_IMAGE_SIZE:
            raise ValueError("Image must be 5 MB or smaller.")

        content_type = getattr(uploaded_file, "type", "") or ""

        allowed = {
            "image/jpeg": "jpg",
            "image/png": "png",
            "image/webp": "webp",
        }

        if content_type not in allowed:
            raise ValueError("Upload a JPG, PNG or WEBP image.")

        extension = allowed[content_type]
        path = f"{user_id}/{uuid.uuid4().hex}.{extension}"

        # Keep the explicit authorization header.
        # This preserves the working Storage upload fix.
        options = {
            "content-type": content_type,
            "upsert": "false",
            "authorization": f"Bearer {self.access_token}",
        }

        self.client.storage.from_(BUCKET_NAME).upload(
            path,
            content,
            file_options=options,
        )

        return (
            self.client.storage
            .from_(BUCKET_NAME)
            .get_public_url(path)
        )

    def delete_product_image(self, artisan_id, image_url):
        self._require_client()
        user_id = self._verify_artisan(artisan_id)

        if not image_url:
            return

        parsed = urlparse(image_url)

        marker = (
            f"/storage/v1/object/public/{BUCKET_NAME}/"
        )

        if marker not in parsed.path:
            return

        path = parsed.path.split(marker, 1)[1]

        if not path.startswith(f"{user_id}/"):
            raise PermissionError(
                "You can only delete images from your own artisan folder."
            )

        self.client.storage.from_(BUCKET_NAME).remove([path])

    # ------------------------------------------------------
    # ARTISAN PROFILES
    # ------------------------------------------------------

    def get_artisans(self):
        self._require_client()

        response = (
            self.client.table("artisans")
            .select("id,name,location,profile")
            .execute()
        )

        return response.data or []

    def get_artisan_by_id(self, artisan_id):
        self._require_client()

        response = (
            self.client.table("artisans")
            .select(
                "id,name,contact_details,location,profile"
            )
            .eq("id", str(artisan_id))
            .limit(1)
            .execute()
        )

        return response.data[0] if response.data else None

    def get_my_artisan_profile(self, user_id):
        self._require_client()
        self._verify_artisan(user_id)

        response = (
            self.client.table("artisans")
            .select("*")
            .eq("id", str(user_id))
            .limit(1)
            .execute()
        )

        return response.data[0] if response.data else None

    def create_or_update_my_profile(
        self,
        user_id,
        name,
        contact_details,
        location,
        profile,
    ):
        self._require_client()
        self._verify_artisan(user_id)

        payload = {
            "id": str(user_id),
            "name": name,
            "contact_details": contact_details or None,
            "location": location or None,
            "profile": profile or None,
        }

        existing = (
            self.client.table("artisans")
            .select("id")
            .eq("id", str(user_id))
            .limit(1)
            .execute()
            .data
        )

        if existing:
            return (
                self.client.table("artisans")
                .update(payload)
                .eq("id", str(user_id))
                .execute()
                .data
            )

        return (
            self.client.table("artisans")
            .insert(payload)
            .execute()
            .data
        )

    # ------------------------------------------------------
    # BUYER ENQUIRIES
    # ------------------------------------------------------

    def create_buyer_enquiry(
        self,
        product_id,
        artisan_id,
        buyer_name,
        buyer_email,
        message,
    ):
        self._require_client()

        payload = {
            "product_id": int(product_id),
            "artisan_id": str(artisan_id),
            "buyer_name": buyer_name.strip(),
            "buyer_email": buyer_email.strip(),
            "message": message.strip(),
            "status": "New",
        }

        return (
            self.client.table("buyer_enquiries")
            .insert(payload)
            .execute()
            .data
        )

    def get_artisan_enquiries(self, artisan_id):
        self._require_client()
        self._verify_artisan(artisan_id)

        response = (
            self.client.table("buyer_enquiries")
            .select("*")
            .eq("artisan_id", str(artisan_id))
            .order("created_at", desc=True)
            .execute()
        )

        return response.data or []

    def update_enquiry_status(
        self,
        enquiry_id,
        artisan_id,
        status,
    ):
        self._require_client()
        self._verify_artisan(artisan_id)

        allowed_statuses = {
            "New",
            "Contacted",
            "Accepted",
            "Declined",
            "Completed",
        }

        if status not in allowed_statuses:
            raise ValueError("Invalid enquiry status.")

        return (
            self.client.table("buyer_enquiries")
            .update({"status": status})
            .eq("id", str(enquiry_id))
            .eq("artisan_id", str(artisan_id))
            .execute()
            .data
        )

    # ------------------------------------------------------
    # PRODUCT REVIEWS
    # ------------------------------------------------------

    def create_review(
        self,
        product_id,
        artisan_id,
        reviewer_name,
        rating,
        review_text,
    ):
        self._require_client()

        if int(rating) not in range(1, 6):
            raise ValueError("Rating must be between 1 and 5.")

        payload = {
            "product_id": int(product_id),
            "artisan_id": str(artisan_id),
            "reviewer_name": reviewer_name.strip(),
            "rating": int(rating),
            "review_text": review_text.strip(),
        }

        return (
            self.client.table("product_reviews")
            .insert(payload)
            .execute()
            .data
        )

    def get_public_reviews(self, artisan_id=None):
        self._require_client()

        query = (
            self.client.table("product_reviews")
            .select("*")
            .order("created_at", desc=True)
        )

        if artisan_id:
            query = query.eq("artisan_id", str(artisan_id))

        response = query.execute()
        return response.data or []

    # ------------------------------------------------------
    # ARTISAN NOTIFICATIONS
    # ------------------------------------------------------

    def get_notifications(self, artisan_id):
        self._require_client()
        self._verify_artisan(artisan_id)

        response = (
            self.client.table("artisan_notifications")
            .select("*")
            .eq("artisan_id", str(artisan_id))
            .order("created_at", desc=True)
            .execute()
        )

        return response.data or []

    def mark_notification_read(
        self,
        notification_id,
        artisan_id,
    ):
        self._require_client()
        self._verify_artisan(artisan_id)

        return (
            self.client.table("artisan_notifications")
            .update({"is_read": True})
            .eq("id", str(notification_id))
            .eq("artisan_id", str(artisan_id))
            .execute()
            .data
        )
