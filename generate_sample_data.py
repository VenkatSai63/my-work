import numpy as np
import pandas as pd


def generate(path: str, n: int = 1200, seed: int = 42) -> None:
    rng = np.random.default_rng(seed)

    categories = ["Accessories", "Displays", "Office Furniture"]
    regions = ["North America", "Europe", "Asia", "South America"]

    products_by_category = {
        "Accessories": ["Wireless Mouse", "Mechanical Keyboard", "USB-C Hub", "Laptop Stand"],
        "Displays": ["HD Monitor", "4K Monitor", "Portable Monitor"],
        "Office Furniture": ["Ergonomic Chair", "Desk Lamp", "Standing Desk"],
    }

    # Create pools
    products = []
    categories_pool = []
    for cat, prods in products_by_category.items():
        for p in prods:
            products.append(p)
            categories_pool.append(cat)

    # Date range across a few years
    start = pd.Timestamp("2023-01-01")
    end = pd.Timestamp("2024-12-31")
    order_dates = pd.to_datetime(rng.integers(start.value // 10**9, end.value // 10**9, size=n), unit="s")

    order_ids = [f"SO-{100001+i}" for i in range(n)]

    cat_idx = rng.integers(0, len(categories_pool), size=n)
    product = np.array(products)[cat_idx]
    category = np.array(categories_pool)[cat_idx]

    region = rng.choice(regions, size=n, replace=True)

    quantity = rng.integers(1, 9, size=n)  # 1..8

    # Base prices per product (roughly realistic)
    price_map = {
        "Wireless Mouse": 240.50,
        "Mechanical Keyboard": 890.00,
        "USB-C Hub": 1450.00,
        "Laptop Stand": 2100.00,
        "HD Monitor": 16500.00,
        "4K Monitor": 29500.00,
        "Portable Monitor": 7200.00,
        "Ergonomic Chair": 24000.00,
        "Desk Lamp": 1800.00,
        "Standing Desk": 42000.00,
    }

    unit_price = np.array([price_map[p] for p in product], dtype=float)

    # Add small pricing noise (kept small to keep Revenue consistent)
    noise = rng.normal(0, 0.01, size=n)  # +/- 1%
    unit_price = unit_price * (1 + noise)
    unit_price = np.round(unit_price, 2)

    revenue = np.round(quantity * unit_price, 2)

    df = pd.DataFrame(
        {
            "Order_ID": order_ids,
            "Order_Date": order_dates.strftime("%Y-%m-%d"),
            "Product": product,
            "Category": category,
            "Region": region,
            "Quantity": quantity,
            "Unit_Price": unit_price,
            "Revenue": revenue,
        }
    )

    df.to_csv(path, index=False)


if __name__ == "__main__":
    generate("sample_sales_data.csv")

