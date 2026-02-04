"""Test data generator for Waresim examples.

Generates realistic warehouse scenarios for testing and demonstration.
"""

from waresim import Warehouse, Agent, Simulation, Task, Location, Product
from waresim.strategies import fifo, nearest_neighbor
from waresim.io import print_metrics, save_metrics_to_csv


def create_sample_products():
    """Create a sample product catalog.

    Returns:
        List of products
    """
    products = {
        "ABC001": Product("ABC001", "Widget Pro", weight=1.2),
        "ABC002": Product("ABC002", "Widget Mini", weight=0.8),
        "ABC003": Product("ABC003", "Gadget Plus", weight=2.5),
        "ABC004": Product("ABC004", "Gadget Basic", weight=1.5),
        "ABC005": Product("ABC005", "Tool Premium", weight=3.0),
        "ABC006": Product("ABC006", "Tool Standard", weight=2.0),
        "ABC007": Product("ABC007", "Component A", weight=0.5),
        "ABC008": Product("ABC008", "Component B", weight=0.3),
        "ABC009": Product("ABC009", "Accessory 1", weight=0.2),
        "ABC010": Product("ABC010", "Accessory 2", weight=0.1),
    }
    return products


def create_sample_warehouse_layout(products):
    """Create a sample warehouse layout with zones.

    Layout:
        Zone A (x: 0-50, y: 0-50):   Fast movers
        Zone B (x: 50-100, y: 0-50):  Medium movers
        Zone C (x: 100-150, y: 0-50): Slow movers
        Shipping (x: 75, y: 100):     Shipping dock

    Returns:
        Warehouse with locations and products
    """
    warehouse = Warehouse("DC_Paris")

    # Zone A - Fast movers (near shipping)
    fast_movers = ["ABC001", "ABC002", "ABC007", "ABC008"]
    for i, sku in enumerate(fast_movers):
        loc = Location(f"A{i+1:02d}", x=20 + i * 8, y=25, product=products[sku])
        warehouse.add_location(loc)

    # Zone B - Medium movers
    medium_movers = ["ABC003", "ABC004", "ABC009"]
    for i, sku in enumerate(medium_movers):
        loc = Location(f"B{i+1:02d}", x=70 + i * 10, y=25, product=products[sku])
        warehouse.add_location(loc)

    # Zone C - Slow movers
    slow_movers = ["ABC005", "ABC006", "ABC010"]
    for i, sku in enumerate(slow_movers):
        loc = Location(f"C{i+1:02d}", x=120 + i * 10, y=25, product=products[sku])
        warehouse.add_location(loc)

    # Shipping dock
    shipping = Location("SHIP", x=75, y=100)
    warehouse.add_location(shipping)

    return warehouse


def generate_orders(num_orders=50, products=None, locations=None):
    """Generate random orders based on product velocity.

    Product velocity:
        - Fast movers (40% of orders): ABC001, ABC002, ABC007, ABC008
        - Medium movers (35% of orders): ABC003, ABC004, ABC009
        - Slow movers (25% of orders): ABC005, ABC006, ABC010

    Args:
        num_orders: Number of orders to generate
        products: Product catalog
        locations: Warehouse locations

    Returns:
        List of tasks representing orders
    """
    import random

    if products is None:
        products = create_sample_products()

    if locations is None:
        warehouse = create_sample_warehouse_layout(products)
        locations = {loc.product.sku: loc for loc in warehouse.locations if loc.product}

    tasks = []
    fast_movers = ["ABC001", "ABC002", "ABC007", "ABC008"]
    medium_movers = ["ABC003", "ABC004", "ABC009"]
    slow_movers = ["ABC005", "ABC006", "ABC010"]

    for order_id in range(num_orders):
        # Select product category based on velocity
        rand = random.random()
        if rand < 0.40:
            sku = random.choice(fast_movers)
        elif rand < 0.75:
            sku = random.choice(medium_movers)
        else:
            sku = random.choice(slow_movers)

        product = products[sku]
        location = locations[sku]
        quantity = random.randint(1, 5)

        task = Task(
            f"ORDER-{order_id+1:04d}",
            product=product,
            quantity=quantity,
            from_location=location,
        )
        tasks.append(task)

    return tasks


def scenario_baseline_comparison():
    """Scenario: Compare FIFO vs Nearest Neighbor on typical day."""
    print("=" * 70)
    print("SCENARIO: Typical Day - Strategy Comparison")
    print("=" * 70)
    print()

    # Setup
    products = create_sample_products()
    warehouse = create_sample_warehouse_layout(products)
    tasks = generate_orders(num_orders=50, products=products)

    print(f"Generated {len(tasks)} orders")
    print(f"Warehouse has {len(warehouse.locations)} locations")
    print()

    # Test FIFO
    print("-" * 70)
    print("FIFO Strategy")
    print("-" * 70)

    warehouse_fifo = Warehouse("DC_Paris")
    for loc in warehouse.locations:
        warehouse_fifo.add_location(Location(loc.id, loc.x, loc.y, loc.product))

    agent_fifo = Agent("A1", location=(75, 100), speed=1.5)  # Start at shipping
    warehouse_fifo.add_agent(agent_fifo)

    sim_fifo = Simulation(warehouse_fifo, tasks.copy())
    sim_fifo.run(duration_seconds=10000, strategy=fifo)

    metrics_fifo = sim_fifo.get_metrics()
    print_metrics(metrics_fifo)
    print()

    # Test Nearest
    print("-" * 70)
    print("Nearest Neighbor Strategy")
    print("-" * 70)

    warehouse_nearest = Warehouse("DC_Paris")
    for loc in warehouse.locations:
        warehouse_nearest.add_location(Location(loc.id, loc.x, loc.y, loc.product))

    agent_nearest = Agent("A1", location=(75, 100), speed=1.5)
    warehouse_nearest.add_agent(agent_nearest)

    sim_nearest = Simulation(warehouse_nearest, tasks.copy())
    sim_nearest.run(duration_seconds=10000, strategy=nearest_neighbor)

    metrics_nearest = sim_nearest.get_metrics()
    print_metrics(metrics_nearest)
    print()

    # Comparison
    print("=" * 70)
    print("COMPARISON")
    print("=" * 70)
    print(f"FIFO completion:      {metrics_fifo['completion_rate']:.1%}")
    print(f"Nearest completion:   {metrics_nearest['completion_rate']:.1%}")
    print()
    print(f"FIFO distance:        {metrics_fifo['total_distance']:.1f}m")
    print(f"Nearest distance:     {metrics_nearest['total_distance']:.1f}m")
    print()

    distance_savings = metrics_fifo['total_distance'] - metrics_nearest['total_distance']
    distance_pct = (distance_savings / metrics_fifo['total_distance']) * 100

    print(f"Distance saved:       {distance_savings:.1f}m ({distance_pct:.1f}%)")
    print(f"Time saved:           {metrics_fifo['total_time'] - metrics_nearest['total_time']:.1f}s")
    print()

    return metrics_fifo, metrics_nearest


def scenario_peak_load():
    """Scenario: Peak load (Black Friday) with 3x normal volume."""
    print("=" * 70)
    print("SCENARIO: Peak Load (Black Friday) - 150 Orders")
    print("=" * 70)
    print()

    products = create_sample_products()
    warehouse = create_sample_warehouse_layout(products)
    tasks = generate_orders(num_orders=150, products=products)

    print(f"Peak volume: {len(tasks)} orders (3x normal)")
    print()

    # Test with different team sizes
    for num_agents in [1, 2, 3, 5]:
        warehouse_test = Warehouse("DC_Paris")
        for loc in warehouse.locations:
            warehouse_test.add_location(Location(loc.id, loc.x, loc.y, loc.product))

        for i in range(num_agents):
            agent = Agent(f"A{i+1}", location=(75, 100), speed=1.5)
            warehouse_test.add_agent(agent)

        sim = Simulation(warehouse_test, tasks.copy())
        sim.run(duration_seconds=3600, strategy=nearest_neighbor)  # 1 hour max

        metrics = sim.get_metrics()
        print(f"{num_agents} agent(s): {metrics['tasks_completed']}/{metrics['tasks_total']} orders "
              f"({metrics['completion_rate']:.1%}) - {metrics['total_distance']:.1f}m")

    print()


def scenario_team_utilization():
    """Scenario: Analyze team utilization."""
    print("=" * 70)
    print("SCENARIO: Team Utilization Analysis")
    print("=" * 70)
    print()

    products = create_sample_products()
    warehouse = create_sample_warehouse_layout(products)
    tasks = generate_orders(num_orders=50, products=products)

    # 3 agents, 50 orders
    warehouse_test = Warehouse("DC_Paris")
    for loc in warehouse.locations:
        warehouse_test.add_location(Location(loc.id, loc.x, loc.y, loc.product))

    agents = []
    for i in range(3):
        agent = Agent(f"A{i+1}", location=(75, 100), speed=1.5)
        agents.append(agent)
        warehouse_test.add_agent(agent)

    sim = Simulation(warehouse_test, tasks)
    sim.run(duration_seconds=10000, strategy=nearest_neighbor)

    metrics = sim.get_metrics()
    print(f"Total orders: {metrics['tasks_total']}")
    print(f"Completed: {metrics['tasks_completed']}")
    print(f"Completion rate: {metrics['completion_rate']:.1%}")
    print()

    # Per-agent stats
    print("Agent Performance:")
    total_tasks = 0
    for agent in agents:
        num_tasks = len(agent.completed_tasks)
        total_tasks += num_tasks
        print(f"  {agent.id}: {num_tasks} tasks, {agent.total_distance:.1f}m traveled")

    print()
    avg_tasks = total_tasks / len(agents)
    print(f"Average tasks per agent: {avg_tasks:.1f}")
    print()


def main():
    """Run all test scenarios."""
    print("\n")
    print("*" * 70)
    print("*" + " " * 68 + "*")
    print("*" + " " * 15 + "WARESIM 0.0.1 - TEST DATA SCENARIOS" + " " * 19 + "*")
    print("*" + " " * 68 + "*")
    print("*" * 70)
    print("\n")

    # Scenario 1: Baseline comparison
    scenario_baseline_comparison()

    # Scenario 2: Peak load
    scenario_peak_load()

    # Scenario 3: Team utilization
    scenario_team_utilization()

    print("=" * 70)
    print("All scenarios complete!")
    print("=" * 70)


if __name__ == "__main__":
    main()
