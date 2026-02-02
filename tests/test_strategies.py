"""Tests for basic strategies."""

import pytest
from waresim.strategies.basic import fifo, nearest_neighbor, random_choice
from waresim.domain.agent import Agent
from waresim.simulation.task import Task
from waresim.domain.product import Product
from waresim.domain.location import Location


class TestStrategies:
    """Test suite for task selection strategies."""

    def test_fifo_with_tasks(self):
        """Test FIFO strategy returns first task."""
        product = Product(sku="ABC123", name="Widget", weight=1.0)
        tasks = [
            Task(f"T{i}", product, quantity=1, from_location=Location(f"L{i}", x=float(i), y=0.0))
            for i in range(3)
        ]

        agent = Agent(agent_id="A1", location=(0.0, 0.0))
        selected = fifo(agent, tasks)

        assert selected is not None
        assert selected.id == "T0"

    def test_fifo_empty_tasks(self):
        """Test FIFO strategy with empty task list."""
        agent = Agent(agent_id="A1", location=(0.0, 0.0))
        selected = fifo(agent, [])

        assert selected is None

    def test_nearest_neighbor_same_distance(self):
        """Test nearest neighbor with tasks at same distance."""
        product = Product(sku="ABC123", name="Widget", weight=1.0)
        loc1 = Location("L1", x=5.0, y=0.0)
        loc2 = Location("L2", x=5.0, y=0.0)  # Same position
        tasks = [
            Task("T1", product, quantity=1, from_location=loc1),
            Task("T2", product, quantity=1, from_location=loc2),
        ]

        agent = Agent(agent_id="A1", location=(0.0, 0.0))
        selected = nearest_neighbor(agent, tasks)

        assert selected is not None
        # Both are at same distance, should return one of them
        assert selected.id in ["T1", "T2"]

    def test_nearest_neighbor_different_distances(self):
        """Test nearest neighbor selects closest task."""
        product = Product(sku="ABC123", name="Widget", weight=1.0)
        loc1 = Location("L1", x=3.0, y=0.0)   # Distance: 3
        loc2 = Location("L2", x=10.0, y=0.0)  # Distance: 10
        loc3 = Location("L3", x=5.0, y=0.0)   # Distance: 5
        tasks = [
            Task("T1", product, quantity=1, from_location=loc1),
            Task("T2", product, quantity=1, from_location=loc2),
            Task("T3", product, quantity=1, from_location=loc3),
        ]

        agent = Agent(agent_id="A1", location=(0.0, 0.0))
        selected = nearest_neighbor(agent, tasks)

        assert selected is not None
        assert selected.id == "T1"  # Closest (distance 3)

    def test_nearest_neighbor_diagonal(self):
        """Test nearest neighbor with diagonal distances."""
        product = Product(sku="ABC123", name="Widget", weight=1.0)
        loc1 = Location("L1", x=3.0, y=4.0)  # Distance: 5 (3-4-5 triangle)
        loc2 = Location("L2", x=10.0, y=0.0)  # Distance: 10
        tasks = [
            Task("T1", product, quantity=1, from_location=loc1),
            Task("T2", product, quantity=1, from_location=loc2),
        ]

        agent = Agent(agent_id="A1", location=(0.0, 0.0))
        selected = nearest_neighbor(agent, tasks)

        assert selected is not None
        assert selected.id == "T1"  # Closest (distance 5 vs 10)

    def test_nearest_neighbor_empty_tasks(self):
        """Test nearest neighbor with empty task list."""
        agent = Agent(agent_id="A1", location=(0.0, 0.0))
        selected = nearest_neighbor(agent, [])

        assert selected is None

    def test_random_choice_returns_task(self):
        """Test random strategy returns a task."""
        product = Product(sku="ABC123", name="Widget", weight=1.0)
        tasks = [
            Task(f"T{i}", product, quantity=1, from_location=Location(f"L{i}", x=float(i), y=0.0))
            for i in range(3)
        ]

        agent = Agent(agent_id="A1", location=(0.0, 0.0))
        selected = random_choice(agent, tasks)

        assert selected is not None
        assert selected.id in ["T0", "T1", "T2"]

    def test_random_choice_empty_tasks(self):
        """Test random strategy with empty task list."""
        agent = Agent(agent_id="A1", location=(0.0, 0.0))
        selected = random_choice(agent, [])

        assert selected is None

    def test_strategies_with_agent_at_different_location(self):
        """Test strategies work with agent at different positions."""
        product = Product(sku="ABC123", name="Widget", weight=1.0)
        loc1 = Location("L1", x=0.0, y=0.0)
        loc2 = Location("L2", x=10.0, y=0.0)
        tasks = [
            Task("T1", product, quantity=1, from_location=loc1),
            Task("T2", product, quantity=1, from_location=loc2),
        ]

        # Agent at (5, 0) - equidistant from both
        agent = Agent(agent_id="A1", location=(5.0, 0.0))

        # FIFO should still return first
        fifo_selected = fifo(agent, tasks)
        assert fifo_selected.id == "T1"

        # Nearest should return either (same distance)
        nearest_selected = nearest_neighbor(agent, tasks)
        assert nearest_selected.id in ["T1", "T2"]

        # Random should return one of them
        random_selected = random_choice(agent, tasks)
        assert random_selected.id in ["T1", "T2"]
