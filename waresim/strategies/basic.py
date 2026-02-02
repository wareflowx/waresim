"""Basic task selection strategies."""

import random
from typing import List, Optional
from waresim.domain.agent import Agent
from waresim.simulation.task import Task


def fifo(agent: Agent, tasks: List[Task]) -> Optional[Task]:
    """First-In-First-Out strategy: select the first task in the list.

    Args:
        agent: The agent selecting a task
        tasks: List of available tasks

    Returns:
        First task or None if no tasks available
    """
    if not tasks:
        return None
    return tasks[0]


def nearest_neighbor(agent: Agent, tasks: List[Task]) -> Optional[Task]:
    """Nearest Neighbor strategy: select the closest task.

    Args:
        agent: The agent selecting a task
        tasks: List of available tasks

    Returns:
        Closest task or None if no tasks available
    """
    if not tasks:
        return None

    def distance_to_agent(task: Task) -> float:
        """Calculate distance from agent to task."""
        dx = task.from_location.x - agent.location[0]
        dy = task.from_location.y - agent.location[1]
        return (dx ** 2 + dy ** 2) ** 0.5

    return min(tasks, key=distance_to_agent)


def random_choice(agent: Agent, tasks: List[Task]) -> Optional[Task]:
    """Random strategy: select a random task.

    Args:
        agent: The agent selecting a task
        tasks: List of available tasks

    Returns:
        Random task or None if no tasks available
    """
    if not tasks:
        return None
    return random.choice(tasks)
