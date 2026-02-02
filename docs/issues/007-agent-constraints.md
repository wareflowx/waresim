# Issue 007: No agent constraint helper classes for different movement types

## Summary

The package supports movement patterns (Cardinal3D) but lacks high-level constraint classes for common agent types (forklifts, pickers, drones) that have specific movement limitations.

## Problem Description

Users must manually implement agent-specific constraints:

```python
# Current: Must implement constraints manually
class ForkliftAgent:
    def get_valid_moves(self, grid, position):
        valid_moves = []
        for direction in Cardinal3D.directions:
            new_pos = add(position, direction)

            # Forklift needs 2-cell wide path
            if not self._has_width_for_turn(grid, new_pos, width=2):
                continue

            # Forklift cannot climb stairs
            if self._is_stair(grid, new_pos):
                continue

            valid_moves.append(direction)
        return valid_moves

    def _has_width_for_turn(self, grid, position, width):
        # Complex implementation...
        pass

    def _is_stair(self, grid, position):
        # Complex implementation...
        pass
```

This is:
- Complex (error-prone)
- Repeated for every agent type
- Not discoverable (no examples)

## Expected Behavior

Built-in constraint classes for common agent types:

```python
from grid_pathfinding import Grid, find_path
from grid_pathfinding.constraints import ForkliftConstraints, PickerConstraints

# Forklift: Needs wide aisles, cannot climb stairs
pathfinder = AStar(
    movement=ForkliftConstraints(
        min_turning_radius=2.0,  # meters
        max_slope=0.05,             # 5% max grade
        requires_width=2.0           # 2 cells wide
    )
)

path = pathfinder.find_path(grid, forklift.position, target)

# Picker: Can move anywhere, faster but limited capacity
pathfinder = AStar(
    movement=PickerConstraints(
        max_speed=1.5,              # m/s
        max_carriable_capacity=20,  # kg
        can_climb_stairs=True
    )
)

# Drone: Can fly over obstacles
pathfinder = AStar(
    movement=DroneConstraints(
        flight_height=5.0,          # meters
        can_fly_over_obstacles=True
    )
)
```

## Why This Matters

1. **Waresim**: Different agent types (pickers, forklifts, receivers)
2. **Robotics**: AGVs, human workers, drones
3. **Games**: Different unit types (infantry, vehicles, aircraft)
4. **Discoverability**: Users see examples of constrained pathfinding
5. **Correctness**: Users don't implement constraints incorrectly

## Common Constraint Types

### Forklift Constraints

**Requirements**:
- Wide turning radius (2-3 cells)
- Cannot climb stairs
- Limited aisle width (2 cells minimum)
- Slower movement but higher capacity

```python
ForkliftConstraints(
    min_turning_radius=2.0,     # 2 cells minimum
    max_slope=0.05,               # 5% grade max
    required_width=2.0,           # 2 cells wide
    can_move_backward=False       # Usually can't reverse
)
```

### Picker Constraints

**Requirements**:
- Can move anywhere
- Faster movement
- Can climb stairs/ramps
- Limited carry capacity

```python
PickerConstraints(
    max_speed=1.5,                 # m/s
    max_carriable_capacity=20,     # kg
    can_climb_stairs=True,
    can_move_backward=True
)
```

### Drone Constraints

**Requirements**:
- Can fly over obstacles
- No turning radius constraint
- Limited by battery
- 3D movement (full freedom)

```python
DroneConstraints(
    flight_height=5.0,              # meters above ground
    can_fly_over_obstacles=True,
    max_vertical_speed=2.0,
    battery_consumption=1.0
)
```

## Acceptance Criteria

- [ ] Base `MovementConstraints` class exists
- [ ] `ForkliftConstraints` class exists
- [ ] `PickerConstraints` class exists
- [ ] `DroneConstraints` class exists (optional, future)
- [ ] Constraints integrate with A* algorithm
- [ ] Documented in constraints module
- [ ] Examples in README showing different agent types

## Suggested Implementation

```python
# grid_pathfinding/constraints.py

class MovementConstraints(ABC):
    """Base class for movement constraints"""

    @abstractmethod
    def get_valid_moves(self, grid, position):
        """
        Get valid moves from current position.

        Args:
            grid: Grid object
            position: Current (x, y, z) position

        Returns:
            List of valid (dx, dy, dz) direction tuples

        Example:
            >>> constraints = PickerConstraints()
            >>> moves = constraints.get_valid_moves(grid, (0,0,0))
            >>> moves
            [(1,0,0), (-1,0,0), (0,1,0), (0,-1,0), (0,0,1), (0,0,-1)]
        """
        pass

    @abstractmethod
    def get_movement_cost(self, from_pos, to_pos, base_cost):
        """
        Get movement cost accounting for constraints.

        Args:
            from_pos: Starting position
            to_pos: Target position
            base_cost: Base movement cost

        Returns:
            Modified cost (usually higher for constrained moves)
        """
        pass


class ForkliftConstraints(MovementConstraints):
    """
    Movement constraints for forklift-type vehicles.

    Forklifts require:
    - Wide aisles for turning
    - Flat surfaces (no stairs)
    - Limited turning radius
    """

    def __init__(self, min_turning_radius=2.0, max_slope=0.05,
                 requires_width=2.0, can_move_backward=False):
        self.min_turning_radius = min_turning_radius
        self.max_slope = max_slope
        self.requires_width = requires_width
        self.can_move_backward = can_move_backward

    def get_valid_moves(self, grid, position):
        """Get valid moves considering forklift constraints"""
        valid_moves = []

        for direction in Cardinal3D.directions:
            new_pos = add(position, direction)

            # Check if position is valid
            if not grid.is_valid(*new_pos):
                continue

            # Check if obstacle
            if grid.is_obstacle(*new_pos):
                continue

            # Check width constraint
            if not self._has_sufficient_width(grid, position, new_pos):
                continue

            # Check slope constraint
            if not self._is_acceptable_slope(grid, position, new_pos):
                continue

            valid_moves.append(direction)

        return valid_moves

    def get_movement_cost(self, from_pos, to_pos, base_cost):
        """Forklifts are slower (higher cost)"""
        # Forklifts are ~2x slower than walking
        return base_cost * 2.0

    def _has_sufficient_width(self, grid, from_pos, to_pos):
        """Check if path is wide enough for forklift"""
        # Simplified: check corridor width
        # Real implementation would check geometry
        return True  # Placeholder

    def _is_acceptable_slope(self, grid, from_pos, to_pos):
        """Check if slope is acceptable"""
        z_diff = abs(to_pos[2] - from_pos[2])
        distance = sqrt(sum((a-b)**2 for a, b in zip(from_pos, to_pos)))

        if distance == 0:
            return True

        slope = z_diff / distance
        return slope <= self.max_slope


class PickerConstraints(MovementConstraints):
    """
    Movement constraints for human pickers.

    Pickers:
    - Can move anywhere
    - Can climb stairs
    - Faster but limited capacity
    """

    def __init__(self, max_speed=1.5, max_capacity=20,
                 can_climb_stairs=True, can_move_backward=True):
        self.max_speed = max_speed
        self.max_capacity = max_capacity
        self.can_climb_stairs = can_climb_stairs
        self.can_move_backward = can_move_backward

    def get_valid_moves(self, grid, position):
        """Pickers can move in any valid direction"""
        # All 6 cardinal directions allowed
        return Cardinal3D.directions.copy()

    def get_movement_cost(self, from_pos, to_pos, base_cost):
        """Pickers have normal movement cost"""
        return base_cost


# Integration with A*
class ConstrainedAStar(AStar):
    def __init__(self, constraints):
        self.constraints = constraints

    def find_path(self, grid, start, goal):
        """Find path respecting agent constraints"""
        # Use A* but filter neighbors by constraints
        # Implementation...
        pass
```

## Usage Examples

### Warehouse Scenario

```python
from grid_pathfinding import Grid, find_path
from grid_pathfinding.constraints import ForkliftConstraints, PickerConstraints

grid = Grid(100, 100, 10)

# Forklift needs wide path through narrow aisle
forklift_pathfinder = AStar(constraints=ForkliftConstraints(
    min_turning_radius=2.0,
    requires_width=2.0
))

forklift_path = forklift_pathfinder.find_path(
    grid,
    forklift.position,
    loading_dock
)

# Picker can take shortcuts through narrow aisles
picker_pathfinder = AStar(constraints=PickerConstraints())
picker_path = picker_pathfinder.find_path(
    grid,
    picker.position,
    picking_location
)
```

### Robotics Scenario

```python
from grid_pathfinding.constraints import AGVConstraints

# AGV with specific requirements
agv = AStar(constraints=AGVConstraints(
    max_speed=2.0,
    requires_clear_path=True,  # No obstacles within 0.5m
    battery_efficiency=0.8
))
```

## Impact

- **Medium priority** for Waresim (different agent types are core feature)
- **High priority** for robotics use case
- **Medium priority** for games (different unit types common)

## Priority

**P2 - Medium Priority**
- Not blocking (can implement manually)
- Significant value add for users
- Aligns with "agent types" concept

## Labels

`enhancement`, `constraints`, `agent-types`, `warehouse`, `robotics`

## Related Issues

- #003: Missing examples (would show constraint usage)
- #001: CongestionCost class (related to agent scenarios)
