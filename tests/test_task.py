"""Tests for Task class."""

import pytest
from waresim.simulation.task import Task
from waresim.domain.product import Product
from waresim.domain.location import Location


class TestTask:
    """Test suite for Task class."""

    def test_create_task(self):
        """Test creating a task with all parameters."""
        product = Product(sku="ABC123", name="Widget", weight=1.0)
        from_loc = Location("L1", x=0.0, y=0.0)
        to_loc = Location("L2", x=10.0, y=0.0)

        task = Task(
            task_id="T1",
            product=product,
            quantity=5,
            from_location=from_loc,
            to_location=to_loc,
        )

        assert task.id == "T1"
        assert task.product.sku == "ABC123"
        assert task.quantity == 5
        assert task.from_location == from_loc
        assert task.to_location == to_loc
        assert task.completed is False

    def test_create_task_without_destination(self):
        """Test creating a task without to_location."""
        product = Product(sku="DEF456", name="Gadget", weight=0.5)
        from_loc = Location("L1", x=0.0, y=0.0)

        task = Task(
            task_id="T2",
            product=product,
            quantity=3,
            from_location=from_loc,
            to_location=None,
        )

        assert task.to_location is None

    def test_task_repr(self):
        """Test string representation of task."""
        product = Product(sku="XYZ789", name="Tool", weight=2.0)
        from_loc = Location("L1", x=0.0, y=0.0)

        task = Task(
            task_id="T3",
            product=product,
            quantity=10,
            from_location=from_loc,
        )

        repr_str = repr(task)
        assert "Task" in repr_str
        assert "T3" in repr_str
        assert "XYZ789" in repr_str
        assert "10" in repr_str

    def test_execute_task(self):
        """Test executing a task."""
        product = Product(sku="ABC123", name="Widget", weight=1.0)
        from_loc = Location("L1", x=0.0, y=0.0)
        task = Task(
            task_id="T1",
            product=product,
            quantity=5,
            from_location=from_loc,
        )

        result = task.execute(agent_location=(0.0, 0.0))

        assert result is True
        assert task.completed is True

    def test_estimate_time_simple(self):
        """Test time estimation for simple movement."""
        product = Product(sku="ABC123", name="Widget", weight=1.0)
        from_loc = Location("L1", x=0.0, y=0.0)
        task = Task(
            task_id="T1",
            product=product,
            quantity=5,
            from_location=from_loc,
        )

        # Move from (0, 0) to (10, 0) at 2 m/s = 5 seconds
        time = task.estimate_time(from_pos=(0.0, 0.0), to_pos=(10.0, 0.0), agent_speed=2.0)

        assert time == 5.0

    def test_estimate_time_diagonal(self):
        """Test time estimation for diagonal movement."""
        product = Product(sku="ABC123", name="Widget", weight=1.0)
        from_loc = Location("L1", x=0.0, y=0.0)
        task = Task(
            task_id="T1",
            product=product,
            quantity=5,
            from_location=from_loc,
        )

        # Move from (0, 0) to (3, 4) at 1 m/s = 5 seconds (3-4-5 triangle)
        time = task.estimate_time(from_pos=(0.0, 0.0), to_pos=(3.0, 4.0), agent_speed=1.0)

        assert time == 5.0

    def test_estimate_time_zero_speed(self):
        """Test time estimation with zero speed."""
        product = Product(sku="ABC123", name="Widget", weight=1.0)
        from_loc = Location("L1", x=0.0, y=0.0)
        task = Task(
            task_id="T1",
            product=product,
            quantity=5,
            from_location=from_loc,
        )

        # Zero speed = infinite time
        time = task.estimate_time(from_pos=(0.0, 0.0), to_pos=(10.0, 0.0), agent_speed=0.0)

        assert time == float("inf")
