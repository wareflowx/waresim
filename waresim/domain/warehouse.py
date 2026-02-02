"""Warehouse entity - container for locations and agents."""

from typing import List
from waresim.domain.location import Location
from waresim.domain.agent import Agent


class Warehouse:
    """Represents a warehouse facility containing locations and agents."""

    def __init__(self, name: str):
        """Initialize a warehouse.

        Args:
            name: Warehouse name/identifier
        """
        self.name = name
        self.locations: List[Location] = []
        self.agents: List[Agent] = []

    def __repr__(self) -> str:
        """String representation of warehouse."""
        return f"Warehouse(name={self.name!r}, locations={len(self.locations)}, agents={len(self.agents)})"

    def add_location(self, location: Location) -> None:
        """Add a location to the warehouse.

        Args:
            location: Location to add
        """
        self.locations.append(location)

    def add_agent(self, agent: Agent) -> None:
        """Add an agent to the warehouse.

        Args:
            agent: Agent to add
        """
        self.agents.append(agent)

    def get_agent(self, agent_id: str):
        """Get an agent by ID.

        Args:
            agent_id: Agent identifier

        Returns:
            Agent if found, None otherwise
        """
        for agent in self.agents:
            if agent.id == agent_id:
                return agent
        return None

    def get_location(self, location_id: str):
        """Get a location by ID.

        Args:
            location_id: Location identifier

        Returns:
            Location if found, None otherwise
        """
        for location in self.locations:
            if location.id == location_id:
                return location
        return None
