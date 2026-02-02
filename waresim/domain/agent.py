"""Agent entity - represents a worker in the warehouse."""

from typing import Callable, List, Optional, TYPE_CHECKING
from waresim.domain.location import Location

if TYPE_CHECKING:
    from waresim.simulation.task import Task


class Agent:
    """Represents an agent (worker/vehicle) in the warehouse."""

    def __init__(
        self,
        agent_id: str,
        location: tuple,
        speed: float = 1.5,
        capacity: int = 10,
    ):
        """Initialize an agent.

        Args:
            agent_id: Unique identifier for this agent
            location: Starting (x, y) coordinates
            speed: Movement speed in m/s (default 1.5)
            capacity: Maximum number of tasks (default 10)
        """
        self.id = agent_id
        self.location = location  # (x, y) tuple
        self.speed = speed
        self.capacity = capacity
        self.assigned_tasks: List["Task"] = []
        self.completed_tasks: List["Task"] = []
        self.total_distance = 0.0

    def __repr__(self) -> str:
        """String representation of agent."""
        return f"Agent(id={self.id!r}, location={self.location}, speed={self.speed})"

    def assign_task(self, task: "Task") -> None:
        """Assign a task to this agent.

        Args:
            task: Task to assign
        """
        if len(self.assigned_tasks) < self.capacity:
            self.assigned_tasks.append(task)

    def pick_next_task(self, available_tasks: List["Task"], strategy: Callable = None) -> Optional["Task"]:
        """Pick the next task using the given strategy.

        Args:
            available_tasks: List of available tasks
            strategy: Strategy function (agent, tasks) -> Task

        Returns:
            Selected task or None if no strategy/no tasks available
        """
        if not available_tasks:
            return None

        if strategy is None:
            # Default: first task (FIFO)
            return available_tasks[0]

        return strategy(self, available_tasks)

    def move_to(self, target_location: tuple) -> float:
        """Move agent to a target location.

        Args:
            target_location: Target (x, y) coordinates

        Returns:
            Distance traveled
        """
        dx = target_location[0] - self.location[0]
        dy = target_location[1] - self.location[1]
        distance = (dx ** 2 + dy ** 2) ** 0.5

        self.location = target_location
        self.total_distance += distance
        return distance

    def complete_task(self, task: "Task") -> None:
        """Mark a task as completed.

        Args:
            task: Task to complete
        """
        task.execute(self.location)
        if task in self.assigned_tasks:
            self.assigned_tasks.remove(task)
        self.completed_tasks.append(task)
