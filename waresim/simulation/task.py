"""Task entity - represents a unit of work in the warehouse."""

from waresim.domain.product import Product
from waresim.domain.location import Location


class Task:
    """Represents a task (pick, move, restock) in the warehouse."""

    def __init__(
        self,
        task_id: str,
        product: Product,
        quantity: int,
        from_location: Location,
        to_location: Location = None,
    ):
        """Initialize a task.

        Args:
            task_id: Unique identifier for this task
            product: Product to move
            quantity: Quantity to move
            from_location: Starting location
            to_location: Destination location (None for pick tasks)
        """
        self.id = task_id
        self.product = product
        self.quantity = quantity
        self.from_location = from_location
        self.to_location = to_location
        self.completed = False

    def __repr__(self) -> str:
        """String representation of task."""
        return f"Task(id={self.id!r}, product={self.product.sku!r}, qty={self.quantity})"

    def execute(self, agent_location: tuple) -> bool:
        """Execute the task.

        Args:
            agent_location: Current (x, y) location of agent

        Returns:
            True if task was executed successfully
        """
        # In 0.0.1, tasks always succeed if executed
        self.completed = True
        return True

    def estimate_time(self, from_pos: tuple, to_pos: tuple, agent_speed: float) -> float:
        """Estimate time to complete this task.

        Args:
            from_pos: Starting (x, y) position
            to_pos: Ending (x, y) position
            agent_speed: Speed of agent in m/s

        Returns:
            Estimated time in seconds
        """
        # Calculate travel distance
        dx = to_pos[0] - from_pos[0]
        dy = to_pos[1] - from_pos[1]
        distance = (dx ** 2 + dy ** 2) ** 0.5

        # Time = distance / speed
        if agent_speed <= 0:
            return float("inf")
        return distance / agent_speed
