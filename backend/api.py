
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.database import Database
from backend.matching_engine import match_products
from backend.smart_search import smart_search


# ==========================================================
# BUYERMATCH API
# ==========================================================

app = FastAPI(
    title="BuyerMatch API",
    description=(
        "API for artisan product discovery, smart search "
        "and buyer-artisan matching."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


def get_database():
    try:
        db = Database()

        if not db.is_configured:
            raise HTTPException(
                status_code=503,
                detail="Supabase is not configured.",
            )

        return db

    except HTTPException:
        raise

    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Database connection unavailable: {exc}",
        )


# ==========================================================
# REQUEST MODELS
# ==========================================================

class MatchRequest(BaseModel):
    product: str = Field(min_length=1, max_length=200)
    budget: float = Field(gt=0)
    quantity: int = Field(gt=0)
    preferred_craft: Optional[str] = "Any Traditional Craft"
    max_delivery_days: int = Field(gt=0)
    description: Optional[str] = ""


class SearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=200)
    craft: Optional[str] = None
    limit: int = Field(default=20, ge=1, le=100)


# ==========================================================
# HEALTH CHECK
# ==========================================================

@app.get("/")
def root():
    return {
        "application": "BuyerMatch",
        "status": "running",
        "version": "1.0.0",
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "BuyerMatch API",
    }


# ==========================================================
# PRODUCT ENDPOINTS
# ==========================================================

@app.get("/api/products")
def list_products():
    """Return published products from Supabase."""

    db = get_database()

    try:
        products = db.get_products()

        return {
            "count": len(products),
            "products": products,
        }

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Could not retrieve products: {exc}",
        )


@app.get("/api/products/{product_id}")
def get_product(product_id: int):
    """Find one product by its ID."""

    db = get_database()

    try:
        products = db.get_products()

        for product in products:
            if int(product.get("id", -1)) == product_id:
                return product

        raise HTTPException(
            status_code=404,
            detail="Product not found.",
        )

    except HTTPException:
        raise

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Could not retrieve product: {exc}",
        )


# ==========================================================
# SMART SEARCH ENDPOINT
# ==========================================================

@app.post("/api/search")
def search_products(request: SearchRequest):
    """Search published products using smart search."""

    db = get_database()

    try:
        products = db.get_products()

        results = smart_search(
            products=products,
            query=request.query,
            craft=request.craft,
            limit=request.limit,
            use_ai=False,
        )

        return {
            "query": request.query,
            "count": len(results),
            "results": results,
        }

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Search failed: {exc}",
        )


# ==========================================================
# MATCHING ENDPOINT
# ==========================================================

@app.post("/api/match")
def find_matches(request: MatchRequest):
    """Calculate relevant artisan matches."""

    db = get_database()

    buyer_request = {
        "product": request.product,
        "description": request.description or "",
        "budget": request.budget,
        "quantity": request.quantity,
        "preferred_craft": request.preferred_craft,
        "max_delivery_days": request.max_delivery_days,
    }

    try:
        products = db.get_products()

        results = match_products(
            products,
            buyer_request,
        )

        output = []

        for result in results:

            product = result.get("product", {})

            output.append({
                "product": product,
                "score": result.get("score"),
                "maximum_score": result.get("maximum_score"),
                "eligible": result.get("eligible"),
                "total_cost": result.get("total_cost"),
                "breakdown": result.get("breakdown"),
                "reasons": result.get("reasons"),
                "blockers": result.get("blockers"),
            })

        return {
            "request": buyer_request,
            "count": len(output),
            "eligible_count": sum(
                1 for item in output
                if item["eligible"]
            ),
            "matches": output,
        }

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Matching failed: {exc}",
        )
