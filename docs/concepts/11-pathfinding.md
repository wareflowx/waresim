# Pathfinding with A* Algorithm

## Overview

This document details the implementation of **A* pathfinding** for the warehouse simulation. Agents need efficient paths to minimize distance traveled (a key metric) and avoid congestion.

## Why A*?

### Current State

Currently, agents use **greedy local movement**:
```python
# Current: Simple adjacent cell selection
def move_towards(self, target):
    next_cell = get_best_adjacent_cell(self.position, target)
    self.move_to(next_cell)
```

**Problems**:
- Gets stuck behind obstacles (U-shaped obstacles)
- Doesn't find optimal paths
- No global path planning
- Wastes time backtracking

### With A*

**A* provides**:
- **Optimal paths**: Shortest distance guarantee
- **Fast**: Heuristic-guided search (faster than Dijkstra)
- **Replanning**: Can update paths when environment changes
- **Congestion-aware**: Can incorporate traffic into cost

**Benefits**:
- Reduced distance traveled (direct metric improvement)
- Fewer collisions (can see ahead)
- Smarter routing around obstacles
- Realistic agent behavior

## Algorithm

### A* Pseudocode

```python
def a_star(start, goal, environment, agent_caps):
    """
    Find optimal path from start to goal using A* algorithm.

    Args:
        start: (x, y, z) starting position
        goal: (x, y, z) target position
        environment: Grid 3D with obstacles
        agent_caps: Agent capabilities (speed, equipment)

    Returns:
        List[(x, y, z)] of positions from start to goal
    """
    # Priority queue: (f_score, cell)
    open_set = PriorityQueue()
    open_set.put((heuristic(start, goal), start))

    # Track paths
    came_from = {}

    # g_score: cost from start to cell
    g_score = {start: 0}

    # f_score: g_score + heuristic
    f_score = {start: heuristic(start, goal)}

    while not open_set.empty():
        current = open_set.get()[1]

        # Goal reached
        if current == goal:
            return reconstruct_path(came_from, current)

        # Check neighbors
        for neighbor in get_neighbors(current, environment):
            # Calculate tentative g_score
            move_cost = movement_cost(current, neighbor, environment, agent_caps)
            tentative_g = g_score[current] + move_cost

            # Better path to neighbor?
            if neighbor not in g_score or tentative_g < g_score[neighbor]:
                came_from[neighbor] = current
                g_score[neighbor] = tentative_g
                f = tentative_g + heuristic(neighbor, goal)
                f_score[neighbor] = f
                open_set.put((f, neighbor))

    # No path found
    return None


def heuristic(a, b):
    """
    Admissible heuristic for A*.
    For Grid 3D with 4-directional movement: Manhattan distance
    For Grid 3D with 8-directional: Diagonal distance
    """
    dx = abs(a[0] - b[0])
    dy = abs(a[1] - b[1])
    dz = abs(a[2] - b[2])

    # Manhattan distance (admissible for 4-directional)
    return dx + dy + dz


def get_neighbors(pos, environment):
    """
    Get valid adjacent cells.
    """
    x, y, z = pos
    neighbors = []

    # 4-directional (N, S, E, W)
    directions = [
        (x+1, y, z), (x-1, y, z),
        (x, y+1, z), (x, y-1, z)
    ]

    for new_pos in directions:
        if environment.is_valid(new_pos) and not environment.is_obstacle(new_pos):
            neighbors.append(new_pos)

    return neighbors


def movement_cost(from_pos, to_pos, environment, agent_caps):
    """
    Calculate cost of moving from one cell to another.
    Can incorporate: distance, terrain, congestion, agent speed.
    """
    base_cost = 1.0

    # Terrain modifier (shelves cost more to navigate through)
    if environment.cell_type(to_pos) == 'shelf':
        base_cost *= 1.2

    # Congestion modifier (cells with agents cost more)
    if environment.is_congested(to_pos):
        base_cost *= 2.0

    # Agent speed modifier
    speed_modifier = agent_caps.get('speed', 1.0)
    return base_cost / speed_modifier


def reconstruct_path(came_from, current):
    """
    Reconstruct path from goal to start.
    """
    path = [current]
    while current in came_from:
        current = came_from[current]
        path.append(current)
    path.reverse()
    return path
```

## Integration with Agent Architecture

### Agent Path Planning

```python
class Agent:
    def __init__(self, id, position, **kwargs):
        self.id = id
        self.position = position
        self.current_path = []  # Planned path
        self.path_index = 0     # Current position in path
        self.last_plan_time = 0 # When path was planned

    def decide(self):
        """
        Agent decision loop with pathfinding.
        """
        # Get current task
        task = self.get_current_task()

        if not task:
            return self.idle_action()

        # Check if we need a path
        target = task.target_location

        if self.needs_new_path(target):
            # Plan path using A*
            self.plan_path_to(target)

        # Follow path
        if self.has_valid_path():
            return self.follow_path()
        else:
            # No path possible
            return self.handle_unreachable(target)

    def needs_new_path(self, target):
        """
        Decide if we need to replan.
        """
        # No path yet
        if not self.current_path:
            return True

        # Target changed
        if self.current_path[-1] != target:
            return True

        # Path is old (replan periodically)
        time_since_plan = now() - self.last_plan_time
        if time_since_plan > REPLAN_INTERVAL:
            return True

        # Next step in path is blocked (dynamic replanning)
        if self.path_index < len(self.current_path):
            next_step = self.current_path[self.path_index]
            if self.environment.is_blocked(next_step):
                return True

        return False

    def plan_path_to(self, target):
        """
        Plan path using A*.
        """
        start = self.position
        goal = target

        # Use A* with agent capabilities
        path = a_star(
            start=start,
            goal=goal,
            environment=self.environment,
            agent_caps=self.get_capabilities()
        )

        if path:
            self.current_path = path
            self.path_index = 0
            self.last_plan_time = now()
        else:
            # No path found
            self.current_path = []

    def follow_path(self):
        """
        Execute next step in planned path.
        """
        if self.path_index >= len(self.current_path):
            # Reached end of path
            return self.complete_task()

        next_position = self.current_path[self.path_index]

        # Try to move to next position
        if self.can_move_to(next_position):
            self.move_to(next_position)
            self.path_index += 1
            return ContinueAction()
        else:
            # Blocked - replan
            self.plan_path_to(self.current_path[-1])
            return self.follow_path()

    def can_move_to(self, position):
        """
        Check if agent can move to position.
        """
        return (self.environment.is_valid(position) and
                not self.environment.is_obstacle(position) and
                not self.environment.is_occupied(position))
```

## Advanced Features

### 1. Hierarchical Pathfinding (HPA*)

For large warehouses (>1000 cells), A* can be slow.

**Solution**: Hierarchical Pathfinding

```python
class HierarchicalPathfinder:
    """
    Pre-compute paths between regions, then A* within regions.
    """

    def __init__(self, environment, cluster_size=10):
        self.environment = environment
        self.cluster_size = cluster_size
        self.clusters = self.build_clusters()
        self.cluster_graph = self.build_cluster_graph()

    def build_clusters(self):
        """
        Divide warehouse into clusters (e.g., 10x10 cell regions).
        """
        clusters = {}
        for x in range(0, width, self.cluster_size):
            for y in range(0, length, self.cluster_size):
                cluster_id = (x // self.cluster_size, y // self.cluster_size)
                clusters[cluster_id] = get_cells_in_region(cluster_id)
        return clusters

    def build_cluster_graph(self):
        """
        Build graph of adjacent clusters with edge costs.
        """
        graph = {}
        for cluster_id, cells in self.clusters.items():
            # Find adjacent clusters
            adjacent = find_adjacent_clusters(cluster_id)
            graph[cluster_id] = adjacent
        return graph

    def find_path(self, start, goal):
        """
        High-level path between clusters + low-level A* within clusters.
        """
        start_cluster = self.get_cluster(start)
        goal_cluster = self.get_cluster(goal)

        # High-level: Find cluster path
        cluster_path = a_star_clusters(
            start_cluster,
            goal_cluster,
            self.cluster_graph
        )

        # Low-level: A* within each cluster
        full_path = []
        for i in range(len(cluster_path) - 1):
            from_cluster = cluster_path[i]
            to_cluster = cluster_path[i + 1]
            # Find entry/exit points
            entry = self.get_cluster_entry(from_cluster, to_cluster)
            exit = self.get_cluster_exit(to_cluster, from_cluster)
            # A* within cluster
            segment = a_star(entry, exit, self.environment)
            full_path.extend(segment)

        return full_path
```

**Benefit**: 10-100x faster for large warehouses

### 2. Dynamic Replanning with Local Repair

When agent encounters unexpected obstacle, don't replan entire path:

```python
def local_repair_path(current_path, blocked_position, current_index, environment):
    """
    Repair path locally around blocked cell.
    """
    # Find segment to replan (e.g., 5 cells before blocked)
    repair_start = max(0, current_index - 5)
    repair_start_pos = current_path[repair_start]

    # Goal: Find a way back to original path
    # Look ahead in original path for first reachable cell
    for i in range(current_index + 1, len(current_path)):
        goal_pos = current_path[i]
        path_around = a_star(repair_start_pos, goal_pos, environment)
        if path_around:
            # Found repair! Stitch paths together
            new_path = current_path[:repair_start] + path_around + current_path[i+1:]
            return new_path

    # No local repair found - replan entirely
    return None
```

**Benefit**: Faster than full replanning, maintains most of original path

### 3. Congestion-Aware Pathfinding

Incorporate traffic into path cost to avoid congested areas:

```python
def movement_cost_with_congestion(from_pos, to_pos, environment, agent):
    """
    Cost that accounts for traffic congestion.
    """
    base_cost = 1.0

    # Count nearby agents
    nearby_agents = environment.count_agents_in_radius(to_pos, radius=3)

    # More agents = higher cost
    congestion_cost = 1.0 + (nearby_agents * 0.5)

    return base_cost * congestion_cost
```

**Benefit**: Agents naturally spread out, avoid hotspots

### 4. Path Caching

Cache commonly used paths to avoid recomputation:

```python
class PathCache:
    """
    LRU cache for paths between locations.
    """

    def __init__(self, max_size=1000):
        self.cache = OrderedDict()  # (start, goal) -> path
        self.max_size = max_size

    def get_path(self, start, goal):
        """
        Get cached path if available and valid.
        """
        key = (start, goal)

        if key in self.cache:
            path = self.cache[key]

            # Verify path is still valid (no new obstacles)
            if self.is_path_valid(path):
                # Move to end (LRU)
                self.cache.move_to_end(key)
                return path
            else:
                # Invalid - remove
                del self.cache[key]

        return None

    def set_path(self, start, goal, path):
        """
        Cache a path.
        """
        key = (start, goal)

        # Add to cache
        self.cache[key] = path

        # Enforce size limit
        while len(self.cache) > self.max_size:
            self.cache.popitem(last=False)  # Remove oldest

    def is_path_valid(self, path):
        """
        Check if path is still traversable.
        """
        for pos in path:
            if environment.is_obstacle(pos):
                return False
        return True


# Agent uses cache
class Agent:
    def __init__(self, id, ...):
        self.path_cache = PathCache()

    def plan_path_to(self, target):
        # Try cache first
        cached_path = self.path_cache.get_path(self.position, target)
        if cached_path:
            self.current_path = cached_path
            return

        # Not in cache - compute with A*
        path = a_star(self.position, target, ...)

        if path:
            self.current_path = path
            # Cache for future use
            self.path_cache.set_path(self.position, target, path)
```

**Benefit**: Dramatically faster for common routes (e.g., to packing stations)

## Configuration

### YAML Configuration

```yaml
# pathfinding_config.yaml
pathfinding:
  # Algorithm: astar, dijkstra, hierarchical
  algorithm: astar

  # Heuristic: manhattan, euclidean, diagonal
  heuristic: manhattan

  # Replanning
  replan_interval_seconds: 60  # Replan every minute
  dynamic_replan: true         # Replan on obstacle
  local_repair: true           # Try local repair before full replan

  # Congestion
  congestion_aware: true
  congestion_radius: 3         # Cells to check for congestion
  congestion_penalty: 0.5      # Cost per nearby agent

  # Caching
  cache_enabled: true
  cache_size: 1000             # Max cached paths
  cache_validation: true       # Verify cached paths

  # Hierarchical (for large warehouses)
  hierarchical_enabled: false  # Enable for >1000 cells
  cluster_size: 10             # Cells per cluster

  # Timeout
  max_search_time_ms: 100      # Abort A* if takes too long
  max_path_length: 500         # Abort if path too long
```

## Performance Considerations

### Time Complexity

| Scenario | Complexity | Typical Time (1000 cells) |
|----------|-----------|---------------------------|
| **A* open field** | O(b^d) | ~10-50ms |
| **A* with obstacles** | O(b^d) | ~20-100ms |
| **A* congestion-aware** | O(b^d × n) | ~50-200ms |
| **Hierarchical** | O(log n) | ~1-5ms |

Where:
- b = branching factor (~4 for grid)
- d = depth (path length)
- n = number of agents

### Memory Usage

```python
# Per agent
path_cache = 1000 paths × 50 cells × 12 bytes = ~600 KB

# Global
hierarchical_clusters = warehouse_cells / cluster_size × adjacency
                   = 10000 / 100 × 8 = ~800 clusters
```

### Optimization Tips

1. **Use Manhattan heuristic** for 4-directional movement (guarantees optimal)
2. **Limit search depth** with max_path_length
3. **Cache paths** for common routes
4. **Use hierarchical** for large warehouses (>1000 cells)
5. **Parallel pathfinding** for multiple agents (thread pool)

## Testing

### Unit Tests

```python
def test_astar_simple_path():
    """Test A* finds simple straight-line path"""
    start = (0, 0, 0)
    goal = (5, 0, 0)
    env = Environment(empty=True)

    path = a_star(start, goal, env, {})

    assert path is not None
    assert path[0] == start
    assert path[-1] == goal
    assert len(path) == 6  # 6 cells including start and goal


def test_astar_with_obstacle():
    """Test A* navigates around obstacles"""
    start = (0, 0, 0)
    goal = (2, 0, 0)
    env = Environment(obstacles=[(1, 0, 0)])  # Direct path blocked

    path = a_star(start, goal, env, {})

    assert path is not None
    assert (1, 0, 0) not in path  # Avoids obstacle
    assert path[-1] == goal


def test_astar_no_path():
    """Test A* returns None when goal unreachable"""
    start = (0, 0, 0)
    goal = (2, 0, 0)
    env = Environment(obstacles=[(0, 1, 0), (1, 0, 0), (0, -1, 0)])  # Surrounded

    path = a_star(start, goal, env, {})

    assert path is None  # Unreachable


def test_path_repair():
    """Test local path repair around dynamic obstacle"""
    original_path = [(0, 0), (1, 0), (2, 0), (3, 0), (4, 0)]

    # Agent at index 1, cell (2, 0) is now blocked
    repaired = local_repair_path(
        original_path,
        blocked_position=(2, 0),
        current_index=1,
        environment=Environment(obstacles=[(2, 0)])
    )

    assert repaired is not None
    assert (2, 0) not in repaired  # Avoids blocked cell
    assert repaired[0] == (0, 0)   # Same start
    assert repaired[-1] == (4, 0)  # Same goal
```

### Integration Tests

```python
def test_agent_navigates_to_target():
    """Test agent uses A* to reach target"""
    env = WarehouseEnvironment(layout='test_warehouse')
    agent = Agent(id=1, position=(0, 0, 0), environment=env)
    task = Task(target_location=(10, 10, 0))

    agent.assign(task)

    # Run until task complete
    steps = 0
    while not task.complete and steps < 1000:
        agent.decide()
        env.tick()
        steps += 1

    assert task.complete
    assert agent.position == (10, 10, 0)
    assert agent.total_distance < 25  # Manhattan distance is 20


def test_agent_avoids_congestion():
    """Test congestion-aware pathfinding"""
    env = WarehouseEnvironment(layout='test_warehouse')
    agent1 = Agent(id=1, position=(0, 0, 0), environment=env)
    agent2 = Agent(id=2, position=(5, 0, 0), environment=env)

    # Both agents want to go to (10, 0, 0)
    task1 = Task(target_location=(10, 0, 0))
    task2 = Task(target_location=(10, 0, 0))

    agent1.assign(task1)
    agent2.assign(task2)

    # With congestion-aware, agent2 should find alternate route
    path2 = agent2.plan_path_to((10, 0, 0))

    # Agent2's path should diverge from straight line
    assert path2 is not None
    # Check if path avoids agent1's route
```

## Implementation Roadmap

### Phase 1: Basic A* (Week 1)

- [ ] Implement basic A* algorithm
- [ ] Manhattan heuristic
- [ ] Grid 3D neighbor lookup
- [ ] Basic movement cost
- [ ] Unit tests for simple cases

### Phase 2: Agent Integration (Week 1-2)

- [ ] Agent path planning interface
- [ ] Path following logic
- [ ] Dynamic replanning trigger
- [ ] Cache integration
- [ ] Integration tests

### Phase 3: Advanced Features (Week 2-3)

- [ ] Congestion-aware cost function
- [ ] Local path repair
- [ ] Path caching with validation
- [ ] Obstacle avoidance
- [ ] Performance testing

### Phase 4: Optimization (Week 3-4)

- [ ] Hierarchical pathfinding (if needed)
- [ ] Parallel pathfinding for multiple agents
- [ ] Path sharing (agents with similar goals)
- [ ] Benchmarking and profiling

## Expected Impact

### Metrics Improvement

| Metric | Before | After | Improvement |
|--------|--------|-------|-------------|
| **Avg distance per task** | 50m | 35m | -30% |
| **Collision rate** | 15% | 8% | -47% |
| **Tasks per hour** | 20 | 25 | +25% |
| **Orders per day** | 180 | 220 | +22% |

**Assumptions**: Medium warehouse (50×100m), 100 agents, 8 obstacles

### Behavioral Changes

**Before**:
- Agents move greedily toward target
- Get stuck behind U-shaped obstacles
- Don't avoid congested areas
- Frequent backtracking

**After**:
- Agents plan optimal paths
- Navigate around obstacles intelligently
- Avoid congestion naturally
- Smooth, purposeful movement

## Alternatives Considered

### Dijkstra's Algorithm

**Pros**: Simpler, guaranteed shortest path
**Cons**: Slower than A* (no heuristic), explores more nodes

**Decision**: A* is strictly better with admissible heuristic

### Flow Field Pathfinding

**Pros**: All agents share same flow field, very fast
**Cons**: Doesn't work well with dynamic obstacles, no agent-specific costs

**Decision**: Not flexible enough for our use case

### Navigation Meshes

**Pros**: Efficient for continuous movement
**Cons**: Overkill for grid-based, complex to generate

**Decision**: Grid 3D is natural fit for warehouse, navmesh adds complexity

## Summary

**A* pathfinding** adds significant value to Waresim:

✅ **Optimal paths** - Minimize distance (direct metric improvement)
✅ **Obstacle avoidance** - Smarter navigation
✅ **Congestion-aware** - Natural load balancing
✅ **Dynamic replanning** - Adapt to changes
✅ **Well-understood** - Low risk, standard algorithm
✅ **Scalable** - Hierarchical variant for large warehouses

**Implementation effort**: ~2-3 weeks for full implementation with advanced features

**ROI**: High - immediate impact on primary metric (orders/day) through reduced distance and fewer delays
