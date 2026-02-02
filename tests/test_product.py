"""Tests for Product class."""

import pytest
from waresim.domain.product import Product


class TestProduct:
    """Test suite for Product class."""

    def test_create_product(self):
        """Test creating a product with all parameters."""
        product = Product(sku="ABC123", name="Widget", weight=1.5)

        assert product.sku == "ABC123"
        assert product.name == "Widget"
        assert product.weight == 1.5

    def test_create_product_default_weight(self):
        """Test creating a product with default weight."""
        product = Product(sku="DEF456", name="Gadget")

        assert product.sku == "DEF456"
        assert product.name == "Gadget"
        assert product.weight == 0.0

    def test_product_repr(self):
        """Test string representation of product."""
        product = Product(sku="XYZ789", name="Tool", weight=2.0)

        repr_str = repr(product)
        assert "Product" in repr_str
        assert "XYZ789" in repr_str
        assert "Tool" in repr_str
        assert "2.0" in repr_str

    def test_product_zero_weight(self):
        """Test product with zero weight."""
        product = Product(sku="ZERO", name="Weightless", weight=0.0)

        assert product.weight == 0.0

    def test_product_negative_weight(self):
        """Test that negative weight is accepted (no validation in 0.0.1)."""
        # In 0.0.1 we don't validate, just store the value
        product = Product(sku="NEG", name="AntiMatter", weight=-1.0)

        assert product.weight == -1.0
