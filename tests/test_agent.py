"""Tests for Agent class."""

import pytest
from waresim.domain.agent import Agent
from waresim.simulation.task import Task
from waresim.domain.product import Product
from waresim.domain.location import Location


class TestAgent:
    """Test suite for Agent class."""

    def test_create_agent(self):
        """Test creating an agent with all parameters."""
        agent = Agent(agent_id="A1", location=(0.0, 0.0), speed=1.5, capacity=10)

        assert agent.id == "A1"
        assert agent.location == (0.0, 0.0)
        assert agent.speed == 1.5
        assert agent.capacity == 10
        assert len(agent.assigned_tasks) == 0
        assert len(agent.completed_tasks) == 0
        assert agent.total_distance == 0.0

    def test_create_agent_defaults(self):
        """Test creating an agent with default values."""
        agent = Agent(agent_id="A2", location=(5.0, 5.0))

        assert agent.speed == 1.5
        assert agent.capacity == 10

    def test_agent_repr(self):
        """Test string representation of agent."""
        agent = Agent(agent_id="A1", location=(0.0, 0.0))

        repr_str = repr(agent)
        assert "Agent" in repr_str
        assert "A1" in repr_str
        assert "(0.0, 0.0)" in repr_str

    def test_assign_task(self):
        """Test assigning a task to an agent."""
        product = Product(sku="ABC123", name="Widget", weight=1.0)
        from_loc = Location("L1", x=10.0, y=0.0)
        task = Task("T1", product, quantity=5, from_location=from_loc)

        agent = Agent(agent_id="A1", location=(0.0, 0.0), capacity=10)
        agent.assign_task(task)

        assert len(agent.assigned_tasks) == 1
        assert task in agent.assigned_tasks

    def test_assign_multiple_tasks(self):
        """Test assigning multiple tasks within capacity."""
        product = Product(sku="ABC123", name="Widget", weight=1.0)
        agent = Agent(agent_id="A1", location=(0.0, 0.0), capacity=3)

        # Assign 3 tasks (at capacity)
        for i in range(3):
            from_loc = Location(f"L{i}", x=float(i * 10), y=0.0)
            task = Task(f"T{i}", product, quantity=1, from_location=from_loc)
            agent.assign_task(task)

        assert len(agent.assigned_tasks) == 3

    def test_assign_task_over_capacity(self):
        """Test that tasks beyond capacity are not assigned."""
        product = Product(sku="ABC123", name="Widget", weight=1.0)
        agent = Agent(agent_id="A1", location=(0.0, 0.0), capacity=2)

        # Try to assign 3 tasks (over capacity)
        assigned_count = 0
        for i in range(3):
            from_loc = Location(f"L{i}", x=float(i * 10), y=0.0)
            task = Task(f"T{i}", product, quantity=1, from_location=from_loc)
            initial_count = len(agent.assigned_tasks)
            agent.assign_task(task)
            if len(agent.assigned_tasks) > initial_count:
                assigned_count += 1

        # Only 2 should be assigned (capacity)
        assert len(agent.assigned_tasks) == 2

    def test_pick_next_task_default(self):
        """Test picking next task with default (FIFO) strategy."""
        product = Product(sku="ABC123", name="Widget", weight=1.0)
        tasks = [
            Task(f"T{i}", product, quantity=1, from_location=Location(f"L{i}", x=float(i), y=0.0))
            for i in range(3)
        ]

        agent = Agent(agent_id="A1", location=(0.0, 0.0))
        selected = agent.pick_next_task(tasks)

        assert selected is not None
        assert selected.id == "T0"  # First task (FIFO)

    def test_pick_next_task_empty_list(self):
        """Test picking task from empty list."""
        agent = Agent(agent_id="A1", location=(0.0, 0.0))
        selected = agent.pick_next_task([])

        assert selected is None

    def test_pick_next_task_with_custom_strategy(self):
        """Test picking task with custom strategy."""
        product = Product(sku="ABC123", name="Widget", weight=1.0)
        loc1 = Location("L1", x=10.0, y=0.0)
        loc2 = Location("L2", x=5.0, y=0.0)
        tasks = [
            Task("T1", product, quantity=1, from_location=loc1),
            Task("T2", product, quantity=1, from_location=loc2),
        ]

        # Strategy: pick task closest to agent
        def nearest_strategy(agent, tasks):
            def distance_to_agent(task):
                dx = task.from_location.x - agent.location[0]
                dy = task.from_location.y - agent.location[1]
                return (dx ** 2 + dy ** 2) ** 0.5

            return min(tasks, key=distance_to_agent)

        agent = Agent(agent_id="A1", location=(0.0, 0.0))
        selected = agent.pick_next_task(tasks, strategy=nearest_strategy)

        assert selected.id == "T2"  # L2 is closer (5.0 vs 10.0)

    def test_move_to(self):
        """Test moving agent to a location."""
        agent = Agent(agent_id="A1", location=(0.0, 0.0))

        distance = agent.move_to((10.0, 0.0))

        assert agent.location == (10.0, 0.0)
        assert distance == 10.0
        assert agent.total_distance == 10.0

    def test_move_to_diagonal(self):
        """Test diagonal movement."""
        agent = Agent(agent_id="A1", location=(0.0, 0.0))

        distance = agent.move_to((3.0, 4.0))

        assert agent.location == (3.0, 4.0)
        assert distance == 5.0  # 3-4-5 triangle
        assert agent.total_distance == 5.0

    def test_complete_task(self):
        """Test completing a task."""
        product = Product(sku="ABC123", name="Widget", weight=1.0)
        from_loc = Location("L1", x=10.0, y=0.0)
        task = Task("T1", product, quantity=5, from_location=from_loc)

        agent = Agent(agent_id="A1", location=(0.0, 0.0))
        agent.assign_task(task)
        agent.complete_task(task)

        assert task.completed is True
        assert len(agent.assigned_tasks) == 0
        assert len(agent.completed_tasks) == 1
        assert task in agent.completed_tasks
