"""Tests for Warehouse class."""

import pytest
from waresim.domain.warehouse import Warehouse
from waresim.domain.location import Location
from waresim.domain.agent import Agent
from waresim.domain.product import Product


class TestWarehouse:
    """Test suite for Warehouse class."""

    def test_create_warehouse(self):
        """Test creating a warehouse."""
        warehouse = Warehouse(name="Test_DC")

        assert warehouse.name == "Test_DC"
        assert len(warehouse.locations) == 0
        assert len(warehouse.agents) == 0

    def test_warehouse_repr(self):
        """Test string representation of warehouse."""
        warehouse = Warehouse(name="Paris_DC")

        repr_str = repr(warehouse)
        assert "Warehouse" in repr_str
        assert "Paris_DC" in repr_str
        assert "locations=0" in repr_str
        assert "agents=0" in repr_str

    def test_add_location(self):
        """Test adding a location to warehouse."""
        warehouse = Warehouse(name="Test_DC")
        location = Location(location_id="L1", x=0.0, y=0.0)

        warehouse.add_location(location)

        assert len(warehouse.locations) == 1
        assert location in warehouse.locations

    def test_add_multiple_locations(self):
        """Test adding multiple locations."""
        warehouse = Warehouse(name="Test_DC")

        for i in range(3):
            location = Location(location_id=f"L{i}", x=float(i * 10), y=0.0)
            warehouse.add_location(location)

        assert len(warehouse.locations) == 3

    def test_add_agent(self):
        """Test adding an agent to warehouse."""
        warehouse = Warehouse(name="Test_DC")
        agent = Agent(agent_id="A1", location=(0.0, 0.0))

        warehouse.add_agent(agent)

        assert len(warehouse.agents) == 1
        assert agent in warehouse.agents

    def test_add_multiple_agents(self):
        """Test adding multiple agents."""
        warehouse = Warehouse(name="Test_DC")

        for i in range(3):
            agent = Agent(agent_id=f"A{i}", location=(float(i), 0.0))
            warehouse.add_agent(agent)

        assert len(warehouse.agents) == 3

    def test_get_agent_existing(self):
        """Test getting an existing agent by ID."""
        warehouse = Warehouse(name="Test_DC")
        agent = Agent(agent_id="A1", location=(0.0, 0.0))
        warehouse.add_agent(agent)

        retrieved = warehouse.get_agent("A1")

        assert retrieved is not None
        assert retrieved.id == "A1"
        assert retrieved is agent

    def test_get_agent_nonexistent(self):
        """Test getting a non-existent agent."""
        warehouse = Warehouse(name="Test_DC")
        agent = Agent(agent_id="A1", location=(0.0, 0.0))
        warehouse.add_agent(agent)

        retrieved = warehouse.get_agent("A999")

        assert retrieved is None

    def test_get_location_existing(self):
        """Test getting an existing location by ID."""
        warehouse = Warehouse(name="Test_DC")
        location = Location(location_id="L1", x=10.0, y=20.0)
        warehouse.add_location(location)

        retrieved = warehouse.get_location("L1")

        assert retrieved is not None
        assert retrieved.id == "L1"
        assert retrieved is location

    def test_get_location_nonexistent(self):
        """Test getting a non-existent location."""
        warehouse = Warehouse(name="Test_DC")
        location = Location(location_id="L1", x=10.0, y=20.0)
        warehouse.add_location(location)

        retrieved = warehouse.get_location("L999")

        assert retrieved is None

    def test_warehouse_with_locations_and_agents(self):
        """Test warehouse with both locations and agents."""
        warehouse = Warehouse(name="Full_DC")

        # Add locations
        for i in range(3):
            location = Location(location_id=f"L{i}", x=float(i), y=0.0)
            warehouse.add_location(location)

        # Add agents
        for i in range(2):
            agent = Agent(agent_id=f"A{i}", location=(0.0, float(i)))
            warehouse.add_agent(agent)

        assert len(warehouse.locations) == 3
        assert len(warehouse.agents) == 2
        assert warehouse.get_location("L1") is not None
        assert warehouse.get_agent("A0") is not None
