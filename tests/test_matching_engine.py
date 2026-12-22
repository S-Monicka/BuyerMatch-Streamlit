
import pytest

from backend.matching_engine import (
    WEIGHTS,
    MAXIMUM_SCORE,
    relevance_score,
    score_product,
    match_products,
    get_matching_summary,
)


@pytest.fixture
def buyer_request():
    return {
        "product": "clay pots",
        "budget": 5000,
        "quantity": 10,
        "preferred_craft": "pottery",
        "max_delivery_days": 15,
    }


@pytest.fixture
def good_product():
    return {
        "id": "product-1",
        "artisan_id": "artisan-1",
        "name": "Terracotta Clay Pots",
        "description": "Handmade traditional clay flower pots",
        "craft": "Pottery",
        "price": 300,
        "capacity": 20,
        "delivery_days": 10,
        "availability": True,
    }


def test_weights_total_100():
    assert sum(WEIGHTS.values()) == 100
    assert MAXIMUM_SCORE == 100


def test_perfect_product_gets_100_points(
    good_product, buyer_request
):
    result = score_product(good_product, buyer_request)

    assert result["score"] == 100
    assert result["maximum_score"] == 100
    assert result["eligible"] is True


def test_score_breakdown_has_all_six_criteria(
    good_product, buyer_request
):
    result = score_product(good_product, buyer_request)

    assert set(result["breakdown"].keys()) == set(WEIGHTS.keys())


def test_score_breakdown_shows_earned_and_maximum_points(
    good_product, buyer_request
):
    result = score_product(good_product, buyer_request)

    for criterion, maximum in WEIGHTS.items():
        details = result["breakdown_details"][criterion]

        assert "earned" in details
        assert "maximum" in details
        assert details["maximum"] == maximum
        assert 0 <= details["earned"] <= maximum


def test_over_budget_product_is_not_eligible(
    good_product, buyer_request
):
    good_product["price"] = 600

    result = score_product(good_product, buyer_request)

    assert result["total_cost"] == 6000
    assert result["breakdown"]["Budget compatibility"] == 0
    assert result["eligible"] is False
    assert any("exceeds" in reason for reason in result["blockers"])


def test_insufficient_capacity_reduces_score(
    good_product, buyer_request
):
    good_product["capacity"] = 5

    result = score_product(good_product, buyer_request)

    assert result["breakdown"]["Production capacity"] == 7.5
    assert result["eligible"] is False


def test_late_delivery_reduces_score(
    good_product, buyer_request
):
    good_product["delivery_days"] = 30

    result = score_product(good_product, buyer_request)

    assert result["breakdown"]["Delivery compatibility"] == 7.5
    assert result["eligible"] is False


def test_wrong_craft_gets_zero_craft_points(
    good_product, buyer_request
):
    good_product["craft"] = "Woodworking"

    result = score_product(good_product, buyer_request)

    assert result["breakdown"]["Preferred craft"] == 0
    assert result["eligible"] is False


def test_unavailable_product_is_not_eligible(
    good_product, buyer_request
):
    good_product["availability"] = False

    result = score_product(good_product, buyer_request)

    assert result["breakdown"]["Availability"] == 0
    assert result["eligible"] is False


def test_irrelevant_products_are_excluded(
    good_product, buyer_request
):
    unrelated_product = {
        **good_product,
        "id": "product-2",
        "name": "Handwoven Cotton Shawl",
        "description": "Traditional handmade textile",
        "craft": "Handloom",
    }

    results = match_products(
        [good_product, unrelated_product],
        buyer_request,
    )

    assert len(results) == 1
    assert results[0]["product"]["id"] == "product-1"


def test_products_without_artisan_id_are_excluded(
    good_product, buyer_request
):
    product_without_artisan = {
        **good_product,
        "id": "product-3",
        "artisan_id": None,
    }

    results = match_products(
        [product_without_artisan],
        buyer_request,
    )

    assert results == []


def test_eligible_products_are_ranked_first(
    good_product, buyer_request
):
    lower_scoring_product = {
        **good_product,
        "id": "product-2",
        "capacity": 5,
    }

    results = match_products(
        [lower_scoring_product, good_product],
        buyer_request,
    )

    assert len(results) == 2
    assert results[0]["eligible"] is True
    assert results[0]["product"]["id"] == "product-1"


def test_empty_results_summary():
    summary = get_matching_summary([])

    assert summary["total_relevant"] == 0
    assert summary["eligible"] == 0
    assert summary["alternatives"] == 0
    assert summary["best_score"] == 0
    assert summary["maximum_score"] == 100
