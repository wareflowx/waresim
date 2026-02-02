"""Example usage of Waresim 0.0.1."""

from waresim import (
    Warehouse,
    Agent,
    Simulation,
    Task,
    Location,
    Product,
)
from waresim.strategies import fifo, nearest_neighbor, random_choice
from waresim.io import print_metrics


def main():
    """Run example simulation comparing different strategies."""
    print("=" * 60)
    print("Waresim 0.0.1 - Example Simulation")
    print("=" * 60)
    print()

    # Create products
    product = Product(sku="ABC123", name="Widget", weight=1.0)

    # Create locations
    locations = [
        Location("L1", x=0.0, y=0.0),
        Location("L2", x=10.0, y=0.0),
        Location("L3", x=0.0, y=10.0),
        Location("L4", x=10.0, y=10.0),
        Location("L5", x=20.0, y=5.0),
    ]

    # Create tasks
    tasks = [
        Task("T1", product, quantity=5, from_location=locations[1]),
        Task("T2", product, quantity=3, from_location=locations[2]),
        Task("T3", product, quantity=2, from_location=locations[3]),
        Task("T4", product, quantity=4, from_location=locations[4]),
        Task("T5", product, quantity=1, from_location=locations[0]),
    ]

    print(f"Created {len(tasks)} tasks at {len(locations)} locations")
    print()

    # Test FIFO strategy
    print("-" * 60)
    print("Testing FIFO Strategy")
    print("-" * 60)

    warehouse_fifo = Warehouse("Test_DC")
    for loc in locations:
        warehouse_fifo.add_location(loc)

    agent = Agent("A1", location=(0.0, 0.0), speed=1.5)
    warehouse_fifo.add_agent(agent)

    sim_fifo = Simulation(warehouse_fifo, tasks.copy())
    sim_fifo.run(duration_seconds=1000.0, strategy=fifo)

    metrics_fifo = sim_fifo.get_metrics()
    print_metrics(metrics_fifo)
    print()

    # Test Nearest Neighbor strategy
    print("-" * 60)
    print("Testing Nearest Neighbor Strategy")
    print("-" * 60)

    warehouse_nearest = Warehouse("Test_DC")
    for loc in locations:
        warehouse_nearest.add_location(loc)

    agent = Agent("A1", location=(0.0, 0.0), speed=1.5)
    warehouse_nearest.add_agent(agent)

    sim_nearest = Simulation(warehouse_nearest, tasks.copy())
    sim_nearest.run(duration_seconds=1000.0, strategy=nearest_neighbor)

    metrics_nearest = sim_nearest.get_metrics()
    print_metrics(metrics_nearest)
    print()

    # Compare results
    print("=" * 60)
    print("Comparison")
    print("=" * 60)
    print(f"FIFO completion rate:      {metrics_fifo['completion_rate']:.1%}")
    print(f"Nearest completion rate:   {metrics_nearest['completion_rate']:.1%}")
    print()
    print(f"FIFO total distance:       {metrics_fifo['total_distance']:.1f}m")
    print(f"Nearest total distance:    {metrics_nearest['total_distance']:.1f}m")
    print()

    distance_improvement = (
        (metrics_fifo['total_distance'] - metrics_nearest['total_distance'])
        / metrics_fifo['total_distance'] * 100
    )

    if distance_improvement > 0:
        print(
            f"[OK] Nearest Neighbor traveled {distance_improvement:.1f}% less distance"
        )
    else:
        print(
            f"[OK] FIFO traveled {-distance_improvement:.1f}% less distance"
        )

    print()
    print("=" * 60)
    print("Simulation complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
