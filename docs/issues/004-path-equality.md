# Issue 004: Path objects lack equality and comparison methods

## Summary

Path objects do not implement `__eq__`, `__hash__`, or comparison methods, making it difficult to:
- Check if two paths are the same
- Use paths as dictionary keys
- Store paths in sets
- Test path equality in unit tests

## Problem Description

Current Path object has no comparison:

```python
path1 = find_path(grid, (0,0,0), (10,10,0))
path2 = find_path(grid, (0,0,0), (10,10,0))

# Problem: Can't compare
path1 == path2  # False (different objects, even if same waypoints)

# Problem: Can't use as dict key
path_dict = {path1: "Route A"}  # TypeError: unhashable type: 'Path'

# Problem: Can't test in unit tests
assert path == expected_path  # Fails even if waypoints identical
```

Users must manually compare waypoints:

```python
# Workaround: Manual comparison
def paths_equal(path1, path2):
    if len(path1) != len(path2):
        return False
    return all(p1 == p2 for p1, p2 in zip(path1.waypoints, path2.waypoints))
```

## Expected Behavior

Path objects should support equality and hashing:

```python
# Same waypoints = equal paths
path1 = find_path(grid, (0,0,0), (10,10,0))
path2 = find_path(grid, (0,0,0), (10,10,0))

assert path1 == path2  # ✅ True (same waypoints)

# Can use as dict key
path_routes = {path1: "Route A", path2: "Route B"}

# Can use in sets
unique_paths = set([path1, path2, path3])

# Hashing works
hash(path1)  # ✅ Returns hash
```

## Why This Matters

1. **Unit testing**: Cannot easily assert path equality
2. **Caching**: Cannot use Path as dict key for custom caches
3. **Comparison**: Cannot check if replanning produced same path
4. **API consistency**: Python objects typically support equality

## Impact

- **Medium priority** for testing (workarounds exist)
- **Low priority** for basic usage (most users don't compare paths)
- **High priority** for advanced usage (custom caches, optimization)

## Acceptance Criteria

- [ ] `Path.__eq__(other)` compares waypoints
- [ ] `Path.__hash__()` returns hash of waypoints
- [ ] Equal paths have equal hashes
- [ ] Documented in Path class API
- [ ] Example in README showing path comparison

## Suggested Implementation

```python
# grid_pathfinding/path.py

class Path:
    def __init__(self, waypoints, total_cost, computation_time_ms, nodes_explored):
        self.waypoints = waypoints
        self.total_cost = total_cost
        self.computation_time_ms = computation_time_ms
        self.nodes_explored = nodes_explored

    def __eq__(self, other):
        """
        Compare paths by waypoints.

        Two paths are equal if they have the same sequence of waypoints.

        Args:
            other: Path object to compare with

        Returns:
            True if paths have identical waypoints

        Example:
            >>> path1 = find_path(grid, (0,0,0), (10,10,0))
            >>> path2 = find_path(grid, (0,0,0), (10,10,0))
            >>> path1 == path2
            True
        """
        if not isinstance(other, Path):
            return False

        return self.waypoints == other.waypoints

    def __hash__(self):
        """
        Hash path for use in dictionaries and sets.

        Returns:
            Hash of waypoint tuple

        Note:
            Two paths with the same waypoints will have the same hash.
            This allows Path objects to be used as dictionary keys.

        Example:
            >>> path = find_path(grid, (0,0,0), (10,10,0))
            >>> route_cache = {path: "Route A"}
        """
        return hash(tuple(self.waypoints))

    def __repr__(self):
        """String representation for debugging"""
        return f"Path(waypoints={len(self.waypoints)}, cost={self.total_cost})"

    # ... rest of Path class ...
```

## Usage Examples

### Unit Testing

```python
def test_path_equality():
    grid = Grid(10, 10, 1)
    path1 = find_path(grid, (0,0,0), (5,5,0))
    path2 = find_path(grid, (0,0,0), (5,5,0))

    # ✅ Clean assertion
    assert path1 == path2

def test_path_caching():
    grid = Grid(10, 10, 1)
    path = find_path(grid, (0,0,0), (5,5,0))

    # ✅ Use as dict key
    cache = {path: "computed"}
    assert cache[path] == "computed"

    # ✅ Use in set
    paths = set()
    paths.add(path)
    assert len(paths) == 1
```

### Advanced Caching

```python
class CustomPathCache:
    """Custom cache using Path as key"""
    def __init__(self):
        self._paths = {}

    def get_or_compute(self, grid, start, goal):
        path = find_path(grid, start, goal)

        # ✅ Path is hashable
        if path in self._paths:
            return self._paths[path]

        # Cache miss
        self._paths[path] = "computed"
        return path
```

## Workarounds

**Current workaround**:
```python
# Manual comparison
def path_equals(path1, path2):
    return path1.waypoints == path2.waypoints

# Manual hashing
def path_hash(path):
    return hash(tuple(path.waypoints))

# Manual dict key
def path_key(path):
    return tuple(path.waypoints)

cache = {path_key(path): "value"}
```

## Priority

**P2 - Medium Priority**
- Not critical for basic usage
- Important for testing and advanced features
- Low effort to implement
- No workaround for using as dict key

## Labels

`enhancement`, `api-change`, `testing`, `equality`, `hashing`

## Related Issues

- #002: Path validation (state tracking)
- #006: Path serialization (state tracking)
