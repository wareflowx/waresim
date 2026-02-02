"""Location entity - represents a position in 2D warehouse space."""

from waresim.domain.product import Product


class Location:
    """Represents a location in the warehouse with 2D coordinates."""

    def __init__(self, location_id: str, x: float, y: float, product: Product = None):
        """Initialize a location.

        Args:
            location_id: Unique identifier for this location
            x: X coordinate in meters
            y: Y coordinate in meters
            product: Product stored at this location (optional)
        """
        self.id = location_id
        self.x = x
        self.y = y
        self.product = product

    def __repr__(self) -> str:
        """String representation of location."""
        return f"Location(id={self.id!r}, x={self.x}, y={self.y})"

    def distance_to(self, other: "Location") -> float:
        """Calculate Euclidean distance to another location.

        Args:
            other: Another location

        Returns:
            Distance in meters
        """
        dx = self.x - other.x
        dy = self.y - other.y
        return (dx ** 2 + dy ** 2) ** 0.5
