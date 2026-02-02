"""Product entity - represents an item in the warehouse."""


class Product:
    """Represents a product with SKU, name, and weight."""

    def __init__(self, sku: str, name: str, weight: float = 0.0):
        """Initialize a product.

        Args:
            sku: Stock Keeping Unit (unique identifier)
            name: Human-readable product name
            weight: Weight in kilograms (default 0.0)
        """
        self.sku = sku
        self.name = name
        self.weight = weight

    def __repr__(self) -> str:
        """String representation of product."""
        return f"Product(sku={self.sku!r}, name={self.name!r}, weight={self.weight})"
