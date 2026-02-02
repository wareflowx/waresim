"""Simulation engine - orchestrates warehouse operations over time."""

from typing import List, Callable, Dict, Any
from waresim.domain.warehouse import Warehouse
from waresim.simulation.task import Task


class Simulation:
    """Orchestrates warehouse simulation with agents and tasks."""

    def __init__(self, warehouse: Warehouse, tasks: List[Task]):
        """Initialize a simulation.

        Args:
            warehouse: Warehouse containing agents and locations
            tasks: List of tasks to complete
        """
        self.warehouse = warehouse
        self.tasks = tasks
        self.pending_tasks: List[Task] = list(tasks)  # Copy of tasks
        self.time = 0.0
        self.total_distance = 0.0

    def step(self, strategy: Callable = None, dt: float = 1.0) -> bool:
        """Advance simulation by one time step.

        Args:
            strategy: Task selection strategy (uses FIFO if None)
            dt: Time delta in seconds (default 1.0)

        Returns:
            True if simulation is still running, False if complete
        """
        # Check if simulation is complete
        if not self.pending_tasks:
            return False

        # Assign and execute tasks for each agent
        for agent in self.warehouse.agents:
            if not self.pending_tasks:
                break

            # Agent picks next task
            if len(agent.assigned_tasks) < agent.capacity:
                task = agent.pick_next_task(self.pending_tasks, strategy)
                if task:
                    agent.assign_task(task)
                    self.pending_tasks.remove(task)

            # Execute assigned tasks
            if agent.assigned_tasks:
                task = agent.assigned_tasks[0]
                # Move to task location
                distance = agent.move_to((task.from_location.x, task.from_location.y))
                # Complete task
                agent.complete_task(task)

        self.time += dt
        return True

    def run(self, duration_seconds: float = 3600.0, strategy: Callable = None, dt: float = 1.0) -> None:
        """Run simulation for a specified duration.

        Args:
            duration_seconds: Maximum simulation time in seconds
            strategy: Task selection strategy
            dt: Time step in seconds
        """
        while self.time < duration_seconds:
            still_running = self.step(strategy=strategy, dt=dt)
            if not still_running:
                break

    def get_metrics(self) -> Dict[str, Any]:
        """Get simulation metrics.

        Returns:
            Dictionary containing metrics
        """
        # Count total completed tasks across all agents
        completed_tasks = sum(len(agent.completed_tasks) for agent in self.warehouse.agents)

        # Calculate total distance
        total_distance = sum(agent.total_distance for agent in self.warehouse.agents)

        return {
            "tasks_completed": completed_tasks,
            "tasks_total": len(self.tasks),
            "completion_rate": completed_tasks / len(self.tasks) if self.tasks else 0.0,
            "total_distance": total_distance,
            "total_time": self.time,
        }
