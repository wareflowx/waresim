"""Tests for Simulation class."""

import pytest
from waresim.simulation.simulation import Simulation
from waresim.domain.warehouse import Warehouse
from waresim.domain.agent import Agent
from waresim.domain.location import Location
from waresim.domain.product import Product
from waresim.simulation.task import Task
from waresim.strategies.basic import fifo, nearest_neighbor


class TestSimulation:
    """Test suite for Simulation class."""

    def test_create_simulation(self):
        """Test creating a simulation."""
        warehouse = Warehouse(name="Test_DC")
        product = Product(sku="ABC123", name="Widget", weight=1.0)
        loc = Location("L1", x=10.0, y=0.0)
        task = Task("T1", product, quantity=5, from_location=loc)

        sim = Simulation(warehouse, [task])

        assert sim.warehouse == warehouse
        assert len(sim.tasks) == 1
        assert len(sim.pending_tasks) == 1
        assert sim.time == 0.0

    def test_step_one_task_one_agent(self):
        """Test stepping through simulation with one task and one agent."""
        warehouse = Warehouse(name="Test_DC")
        agent = Agent(agent_id="A1", location=(0.0, 0.0))
        warehouse.add_agent(agent)

        product = Product(sku="ABC123", name="Widget", weight=1.0)
        loc = Location("L1", x=10.0, y=0.0)
        task = Task("T1", product, quantity=5, from_location=loc)

        sim = Simulation(warehouse, [task])
        sim.step()

        assert len(agent.completed_tasks) == 1
        assert len(sim.pending_tasks) == 0
        assert agent.total_distance == 10.0

    def test_step_multiple_tasks(self):
        """Test stepping through multiple tasks."""
        warehouse = Warehouse(name="Test_DC")
        agent = Agent(agent_id="A1", location=(0.0, 0.0), capacity=10)
        warehouse.add_agent(agent)

        product = Product(sku="ABC123", name="Widget", weight=1.0)
        tasks = [
            Task(f"T{i}", product, quantity=1, from_location=Location(f"L{i}", x=float(i * 10), y=0.0))
            for i in range(3)
        ]

        sim = Simulation(warehouse, tasks)

        # First step
        sim.step()
        assert len(agent.completed_tasks) == 1
        assert len(sim.pending_tasks) == 2

        # Second step
        sim.step()
        assert len(agent.completed_tasks) == 2
        assert len(sim.pending_tasks) == 1

        # Third step
        sim.step()
        assert len(agent.completed_tasks) == 3
        assert len(sim.pending_tasks) == 0

    def test_step_returns_false_when_complete(self):
        """Test that step returns False when all tasks are complete."""
        warehouse = Warehouse(name="Test_DC")
        agent = Agent(agent_id="A1", location=(0.0, 0.0))
        warehouse.add_agent(agent)

        product = Product(sku="ABC123", name="Widget", weight=1.0)
        loc = Location("L1", x=10.0, y=0.0)
        task = Task("T1", product, quantity=5, from_location=loc)

        sim = Simulation(warehouse, [task])

        # First step completes the task
        result = sim.step()
        assert result is True  # Still running (time advances)

        # Second step - no more tasks
        result = sim.step()
        assert result is False  # Simulation complete

    def test_run_with_duration(self):
        """Test running simulation for a duration."""
        warehouse = Warehouse(name="Test_DC")
        agent = Agent(agent_id="A1", location=(0.0, 0.0))
        warehouse.add_agent(agent)

        product = Product(sku="ABC123", name="Widget", weight=1.0)
        loc = Location("L1", x=10.0, y=0.0)
        task = Task("T1", product, quantity=5, from_location=loc)

        sim = Simulation(warehouse, [task])
        sim.run(duration_seconds=10.0)

        assert len(agent.completed_tasks) == 1
        assert sim.time >= 1.0  # At least one time step

    def test_run_completes_all_tasks(self):
        """Test that run completes all tasks."""
        warehouse = Warehouse(name="Test_DC")
        agent = Agent(agent_id="A1", location=(0.0, 0.0))
        warehouse.add_agent(agent)

        product = Product(sku="ABC123", name="Widget", weight=1.0)
        tasks = [
            Task(f"T{i}", product, quantity=1, from_location=Location(f"L{i}", x=float(i * 5), y=0.0))
            for i in range(5)
        ]

        sim = Simulation(warehouse, tasks)
        sim.run(duration_seconds=100.0)

        assert len(agent.completed_tasks) == 5
        assert len(sim.pending_tasks) == 0

    def test_get_metrics(self):
        """Test getting simulation metrics."""
        warehouse = Warehouse(name="Test_DC")
        agent = Agent(agent_id="A1", location=(0.0, 0.0))
        warehouse.add_agent(agent)

        product = Product(sku="ABC123", name="Widget", weight=1.0)
        tasks = [
            Task(f"T{i}", product, quantity=1, from_location=Location(f"L{i}", x=float(i * 10), y=0.0))
            for i in range(3)
        ]

        sim = Simulation(warehouse, tasks)
        sim.run(duration_seconds=100.0)

        metrics = sim.get_metrics()

        assert metrics["tasks_completed"] == 3
        assert metrics["tasks_total"] == 3
        assert metrics["completion_rate"] == 1.0
        # Agent starts at (0,0), moves to:
        # L0 at x=0: distance 0
        # L1 at x=10: distance 10 (from 0 to 10)
        # L2 at x=20: distance 10 (from 10 to 20)
        # Total = 20
        assert metrics["total_distance"] == 20.0
        assert metrics["total_time"] > 0

    def test_get_metrics_partial_completion(self):
        """Test metrics with partially completed tasks."""
        warehouse = Warehouse(name="Test_DC")
        agent = Agent(agent_id="A1", location=(0.0, 0.0))
        warehouse.add_agent(agent)

        product = Product(sku="ABC123", name="Widget", weight=1.0)
        tasks = [
            Task(f"T{i}", product, quantity=1, from_location=Location(f"L{i}", x=float(i * 10), y=0.0))
            for i in range(10)
        ]

        sim = Simulation(warehouse, tasks)
        sim.run(duration_seconds=2.0)  # Only time for 2 tasks

        metrics = sim.get_metrics()

        assert metrics["tasks_completed"] <= 2
        assert metrics["tasks_total"] == 10
        assert metrics["completion_rate"] <= 0.2

    def test_simulation_with_strategy(self):
        """Test simulation with custom strategy."""
        product = Product(sku="ABC123", name="Widget", weight=1.0)
        # Create tasks at different distances
        loc1 = Location("L1", x=5.0, y=0.0)   # Close
        loc2 = Location("L2", x=20.0, y=0.0)  # Far

        # With FIFO, should pick T1 first (far)
        warehouse_fifo = Warehouse(name="Test_DC")
        agent_fifo = Agent(agent_id="A1", location=(0.0, 0.0))
        warehouse_fifo.add_agent(agent_fifo)
        tasks_fifo = [
            Task("T1", product, quantity=1, from_location=loc2),  # Far first
            Task("T2", product, quantity=1, from_location=loc1),  # Close second
        ]
        sim_fifo = Simulation(warehouse_fifo, tasks_fifo)
        sim_fifo.run(duration_seconds=100.0, strategy=fifo)

        # With nearest_neighbor, should pick T2 first (close)
        warehouse_nearest = Warehouse(name="Test_DC")
        agent_nearest = Agent(agent_id="A1", location=(0.0, 0.0))
        warehouse_nearest.add_agent(agent_nearest)
        tasks_nearest = [
            Task("T1", product, quantity=1, from_location=loc2),  # Far first
            Task("T2", product, quantity=1, from_location=loc1),  # Close second
        ]
        sim_nearest = Simulation(warehouse_nearest, tasks_nearest)
        sim_nearest.run(duration_seconds=100.0, strategy=nearest_neighbor)

        # FIFO: moves to x=20 (dist=20), then to x=5 (dist=15) = 35
        # Nearest: moves to x=5 (dist=5), then to x=20 (dist=15) = 20
        assert agent_fifo.total_distance == 35.0
        assert agent_nearest.total_distance == 20.0

    def test_simulation_with_no_tasks(self):
        """Test simulation with no tasks."""
        warehouse = Warehouse(name="Test_DC")
        agent = Agent(agent_id="A1", location=(0.0, 0.0))
        warehouse.add_agent(agent)

        sim = Simulation(warehouse, [])
        sim.run(duration_seconds=10.0)

        metrics = sim.get_metrics()

        assert metrics["tasks_completed"] == 0
        assert metrics["tasks_total"] == 0
        assert metrics["completion_rate"] == 0.0
        assert metrics["total_distance"] == 0.0

    def test_simulation_with_no_agents(self):
        """Test simulation with no agents."""
        warehouse = Warehouse(name="Test_DC")
        # No agents added

        product = Product(sku="ABC123", name="Widget", weight=1.0)
        loc = Location("L1", x=10.0, y=0.0)
        task = Task("T1", product, quantity=5, from_location=loc)

        sim = Simulation(warehouse, [task])
        sim.run(duration_seconds=10.0)

        metrics = sim.get_metrics()

        # No agents = no tasks completed
        assert metrics["tasks_completed"] == 0
        assert len(sim.pending_tasks) == 1
