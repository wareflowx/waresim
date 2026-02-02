# Issue 002: No Path.is_valid() method for cache invalidation

## Summary

Path objects have no built-in validation method to check if they're still traversable after the grid state changes (e.g., new obstacles added). This makes cache invalidation manual and error-prone.

## Problem Description

When using `PathCache`, cached paths may become invalid if obstacles are added to the grid:

```python
from grid_pathfinding.cache import PathCache

cache = PathCache(max_size=100)

# Cache a path
path1 = cache.get_or_compute(grid, (0,0,0), (99,99,9))

# Later: obstacle added to grid
grid.set_obstacle(50, 50, 0, True)

# Problem: cached path might now be invalid
path2 = cache.get_or_compute(grid, (0,0,0), (99,99,9))
# → Returns cached path even though it may now be blocked!
```

Users must manually validate paths:

```python
# Current workaround (manual validation required)
def is_path_valid(path, grid):
    for pos in path.waypoints:
        if grid.is_obstacle(*pos):
            return False
    return True

# Must call before using cached path
if not is_path_valid(cached_path, grid):
    cache.invalidate(start, goal)
    path = cache.get_or_compute(grid, start, goal)
```

## Expected Behavior

Path object should have built-in validation:

```python
# Desired API
path = find_path(grid, start, goal)

# Later, after grid changes...
if not path.is_valid(grid):
    # Path is blocked, need to recompute
    pass

# With cache
cache = PathCache(max_size=100)
cached_path = cache.get_or_compute(grid, start, goal)

# Grid changes...
grid.set_obstacle(50, 50, 0, True)

# Auto-validate in cache
path = cache.get_or_compute(grid, start, goal)
# → Cache should check is_valid() internally
```

## Why This Matters

1. **Cache integrity**: Cached paths may be invalid after grid updates
2. **Dynamic environments**: Warehouses/games have frequent obstacle changes
3. **Error prevention**: Users may use invalid paths without knowing
4. **Manual work**: Every cache user must implement validation themselves

## Impact

- **Medium priority** for all use cases (warehouses, games, robotics)
- **High impact** when using `PathCache` (which is recommended)
- **Safety**: Could lead to agents getting stuck if using invalid cached paths

## Acceptance Criteria

- [ ] `Path.is_valid(grid)` method exists
- [ ] Returns `True` if all waypoints are free
- [ ] Returns `False` if any waypoint is blocked
- [ ] Efficient implementation (doesn't create new list)
- [ ] Documented in Path class API reference
- [ ] Example in README showing cache invalidation

## Suggested Implementation

```python
# grid_pathfinding/path.py

class Path:
    # ... existing code ...

    def is_valid(self, grid):
        """
        Check if path is still traversable (no obstacles).

        Args:
            grid: Grid object to check against

        Returns:
            True if all waypoints in path are not obstacles
            False if any waypoint is blocked

        Example:
            >>> path = find_path(grid, (0,0,0), (9,9,0))
            >>> path.is_valid(grid)
            True
            >>> grid.set_obstacle(5, 5, 0, True)
            >>> path.is_valid(grid)
            False
        """
        for pos in self.waypoints:
            if grid.is_obstacle(*pos):
                return False
        return True
```

For cache integration:

```python
# grid_pathfinding/cache.py

class PathCache:
    # ... existing code ...

    def get_or_compute(self, grid, start, goal, algorithm=None):
        """
        Get cached path if available and valid, otherwise compute.

        Enhanced to validate cached paths.
        """
        cache_key = (start, goal)

        # Check cache
        if cache_key in self._cache:
            cached_path = self._cache[cache_key]

            # ✅ NEW: Validate before returning
            if not cached_path.is_valid(grid):
                # Invalid path, remove from cache
                del self._cache[cache_key]
                self._stats['invalidations'] += 1
            else:
                # Valid cached path
                self._stats['hits'] += 1
                return cached_path

        # Compute new path
        path = self._compute(grid, start, goal, algorithm)
        self._cache[cache_key] = path
        self._stats['misses'] += 1
        return path
```

## Workarounds

**Option 1: Manual validation before use**
```python
def safe_get_path(cache, grid, start, goal):
    path = cache.get(start, goal)
    if path and not is_path_valid(path, grid):
        cache.invalidate(start, goal)
        path = cache.get_or_compute(grid, start, goal)
    return path
```

**Option 2: Disable caching for dynamic environments**
```python
# Don't use cache if obstacles change frequently
path = find_path(grid, start, goal)  # Always compute fresh
```

**Option 3: Time-based cache expiration**
```python
# Short cache TTL if environment changes frequently
cache = PathCache(max_size=100, ttl_seconds=60)
```

## Priority

**P2 - Medium Priority**
- Not critical for static grids
- Important for dynamic environments (warehouses, games)
- Safety issue (agents could get stuck)

## Labels

`enhancement`, `cache`, `validation`, `safety`, `api-change`

## Related Issues

- #001: CongestionCost class (depends on grid state changes)
- #006: Path serialization (state tracking)
