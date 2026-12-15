
import random
import time

from algorithms import binary_search


def run_benchmark():
    """Compare list, binary search and set lookup performance."""

    sizes = [1000, 10000, 100000, 1000000]
    lookups = 500

    print("\nLOOKUP PERFORMANCE BENCHMARK")
    print("-" * 75)
    print(f"{'N':<12}{'List (s)':<18}{'Binary Search (s)':<22}{'Set (s)':<15}")
    print("-" * 75)

    random.seed(42)

    for n in sizes:
        numbers = list(range(n))
        number_set = set(numbers)

        targets = [random.randrange(n) for _ in range(lookups)]

        start = time.perf_counter()
        for x in targets:
            x in numbers
        list_time = time.perf_counter() - start

        start = time.perf_counter()
        for x in targets:
            binary_search(numbers, x)
        binary_time = time.perf_counter() - start

        start = time.perf_counter()
        for x in targets:
            x in number_set
        set_time = time.perf_counter() - start

        print(
            f"{n:<12}"
            f"{list_time:<18.6f}"
            f"{binary_time:<22.6f}"
            f"{set_time:<15.6f}"
        )

    print("-" * 75)


if __name__ == "__main__":
    run_benchmark()
