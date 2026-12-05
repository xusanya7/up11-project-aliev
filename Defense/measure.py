import argparse
import statistics
import time

from src.app.store import Store


def measure(action, repeats=100):
    action()
    samples = []
    for _ in range(repeats):
        start = time.perf_counter_ns()
        action()
        samples.append((time.perf_counter_ns() - start) / 1_000_000)
    return {
        "runs": repeats,
        "median_ms": round(statistics.median(samples), 3),
        "p95_ms": round(statistics.quantiles(samples, n=20, method="inclusive")[18], 3),
    }


def main():
    parser = argparse.ArgumentParser(description="Сравнить время чтения каталога и заказов.")
    parser.add_argument("--repeats", type=int, default=100)
    args = parser.parse_args()
    if args.repeats < 2:
        parser.error("--repeats должно быть не меньше двух")
    store = Store()
    try:
        customer = store.login("client01")
        manager = store.login("manager1")
        checks = {
            "guest_catalog": lambda: store.catalog(None),
            "filtered_catalog": lambda: store.catalog(customer, "поплавок", "Поплавки", 1),
            "stock": lambda: store.stock(1),
            "staff_orders": lambda: store.orders(manager),
        }
        for name, action in checks.items():
            print(name, measure(action, args.repeats))
    finally:
        store.close()


if __name__ == "__main__":
    main()
