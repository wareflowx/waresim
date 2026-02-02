"""Tests for Location class."""

import pytest
from waresim.domain.location import Location
from waresim.domain.product import Product


class TestLocation:
    """Test suite for Location class."""

    def test_create_location(self):
        """Test creating a location with coordinates."""
        location = Location(location_id="L1", x=10.0, y=20.0)

        assert location.id == "L1"
        assert location.x == 10.0
        assert location.y == 20.0
        assert location.product is None

    def test_create_location_with_product(self):
        """Test creating a location with a product."""
        product = Product(sku="ABC123", name="Widget", weight=1.5)
        location = Location(location_id="L2", x=5.0, y=15.0, product=product)

        assert location.id == "L2"
        assert location.product is not None
        assert location.product.sku == "ABC123"

    def test_location_repr(self):
        """Test string representation of location."""
        location = Location(location_id="A1", x=0.0, y=0.0)

        repr_str = repr(location)
        assert "Location" in repr_str
        assert "A1" in repr_str
        assert "0.0" in repr_str

    def test_distance_to_same_location(self):
        """Test distance to same location is zero."""
        location = Location(location_id="L1", x=10.0, y=20.0)

        distance = location.distance_to(location)

        assert distance == 0.0

    def test_distance_to_different_location(self):
        """Test Euclidean distance calculation."""
        loc1 = Location(location_id="L1", x=0.0, y=0.0)
        loc2 = Location(location_id="L2", x=3.0, y=4.0)

        distance = loc1.distance_to(loc2)

        # 3-4-5 triangle: sqrt(3^2 + 4^2) = 5
        assert distance == 5.0

    def test_distance_symmetry(self):
        """Test that distance is symmetric."""
        loc1 = Location(location_id="L1", x=10.0, y=20.0)
        loc2 = Location(location_id="L2", x=15.0, y=25.0)

        distance_1_to_2 = loc1.distance_to(loc2)
        distance_2_to_1 = loc2.distance_to(loc1)

        assert distance_1_to_2 == distance_2_to_1

    def test_negative_coordinates(self):
        """Test location with negative coordinates."""
        location = Location(location_id="NEG", x=-10.0, y=-20.0)

        assert location.x == -10.0
        assert location.y == -20.0
