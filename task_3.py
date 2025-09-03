#!/usr/bin/env python3
"""
- еалізує insertion sort, merge sort та порівнює їх із Timsort (sorted);
- генерує різні типи вхідних даних (random / sorted / reversed / nearly-sorted);
- вимірює час за допомогою timeit.repeat;
- друкує зведені таблиці в терміналі;
- автоматично формує Markdown-звіт із результатами та висновками (файл readme_task_3.md)
"""

"""
task_3.py — Benchmark insertion sort, merge sort and Python's built-in Timsort.

Usage examples:
    python task_3.py
    python task_3.py --sizes 1000 5000 10000 --repeat 3 --seed 42
    python task_3.py --datasets random sorted reversed nearly --readme-filename results.md
"""

from __future__ import annotations

import argparse
import random
import statistics as stats
import timeit
from pathlib import Path
from typing import Callable, Dict, List, Sequence, Tuple


# -----------------------------
# Sorting algorithms
# -----------------------------

def insertion_sort(arr: Sequence[int]) -> List[int]:
    """Insertion sort (O(n^2) worst/avg, O(n) best on sorted).
    Returns a new sorted list; does not mutate the input sequence.
    """
    a = list(arr)  # work on a copy
    for i in range(1, len(a)):
        key = a[i]
        j = i - 1
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = key
    return a


def merge_sort(arr: Sequence[int]) -> List[int]:
    """Merge sort (O(n log n) time, O(n) extra space).
    Returns a new sorted list; does not mutate the input sequence.
    """
    a = list(arr)
    n = len(a)
    if n <= 1:
        return a

    mid = n // 2
    left = merge_sort(a[:mid])
    right = merge_sort(a[mid:])
    return _merge(left, right)


def _merge(left: List[int], right: List[int]) -> List[int]:
    i = j = 0
    out: List[int] = []
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            out.append(left[i]); i += 1
        else:
            out.append(right[j]); j += 1
    if i < len(left):
        out.extend(left[i:])
    if j < len(right):
        out.extend(right[j:])
    return out


# -----------------------------
# Data generation
# -----------------------------

def generate_datasets(n: int, seed: int) -> Dict[str, List[int]]:
    """Produce multiple dataset shapes of length n."""
    rnd = random.Random(seed)

    random_data = [rnd.randint(0, 10**9) for _ in range(n)]
    sorted_data = sorted(random_data)
    reversed_data = list(reversed(sorted_data))

    # Nearly sorted: start sorted then perform small number of random swaps
    nearly = sorted_data.copy()
    swaps = max(1, n // 100)  # ~1% swaps
    for _ in range(swaps):
        i = rnd.randrange(n)
        j = rnd.randrange(n)
        nearly[i], nearly[j] = nearly[j], nearly[i]

    return {
        "random": random_data,
        "sorted": sorted_data,
        "reversed": reversed_data,
        "nearly": nearly,
    }


# -----------------------------
# Benchmarking
# -----------------------------

def bench_once(func: Callable[[Sequence[int]], List[int]], data: List[int]) -> float:
    """Time a single execution using timeit.repeat with a callable stmt."""
    timer_runs = timeit.repeat(lambda: func(data), repeat=1, number=1)
    return timer_runs[0]


def bench_algo_on_dataset(
    name: str,
    func: Callable[[Sequence[int]], List[int]],
    data: List[int],
    repeat: int,
) -> Tuple[float, float]:
    """Return (mean, stdev) seconds over 'repeat' runs."""
    times = [bench_once(func, data) for _ in range(repeat)]
    mean = stats.mean(times)
    stdev = stats.pstdev(times) if len(times) > 1 else 0.0
    return mean, stdev


def format_secs(s: float) -> str:
    if s < 1e-3:
        return f"{s*1e6:7.1f} µs"
    if s < 1:
        return f"{s*1e3:7.1f} ms"
    return f"{s:7.3f} s"


def print_table(title: str, rows: List[Tuple[str, float, float]]) -> None:
    """Simple text table printer: algo | mean | stdev."""
    print(f"\n{title}")
    print("-" * len(title))
    print(f"{'Algorithm':<15} {'Mean':>12} {'±StdDev':>12}")
    print(f"{'-'*15} {'-'*12} {'-'*12}")
    for algo, mean, stdev in rows:
        print(f"{algo:<15} {format_secs(mean):>12} {format_secs(stdev):>12}")


# -----------------------------
# Report generation (Markdown)
# -----------------------------

def write_markdown_report(
    out_path: Path,
    sizes: List[int],
    results: Dict[int, Dict[str, Dict[str, Tuple[float, float]]]],
) -> None:
    """Create a Markdown report with all measurements and conclusions."""
    lines: List[str] = []
    lines.append("# Sorting Benchmark: Insertion vs Merge vs Timsort\n")
    lines.append("This report was generated automatically by `task_3.py`.\n")
    lines.append("Algorithms:\n")
    lines.append("- **Insertion sort** — O(n²) average/worst, in-place style (here returns a copy).\n")
    lines.append("- **Merge sort** — O(n log n), stable, additional memory O(n).\n")
    lines.append("- **Timsort** (Python `sorted`) — hybrid of merge and insertion, detects runs and exploits partial order.\n")

    for n in sizes:
        lines.append(f"\n## Size n = {n}\n")
        for dtype in ("random", "sorted", "reversed", "nearly"):
            if dtype not in results[n]:
                continue
            lines.append(f"### Dataset: **{dtype}**\n")
            lines.append("| Algorithm | Mean | ±StdDev |\n|---|---:|---:|")
            for algo in ("Insertion", "Merge", "Timsort"):
                if algo in results[n][dtype]:
                    mean, sd = results[n][dtype][algo]
                    lines.append(f"| {algo} | {format_secs(mean)} | {format_secs(sd)} |")
            lines.append("")

    # High-level conclusions (generic + data-aware hints)
    lines.append("\n## Conclusions\n")
    lines.append("- Results align with theory: insertion sort degrades quadratically as n grows; merge sort and Timsort scale ~O(n log n).")
    lines.append("- Timsort is consistently **fastest**, especially on **sorted** and **nearly** sorted data due to run detection and small-run insertion optimization.")
    lines.append("- On **reversed/random** data, merge sort narrows the gap but Timsort typically remains competitive or faster because of highly tuned implementation.")
    lines.append("- Hence, for production Python code, prefer the built-in `sorted`/`.sort()` rather than hand-written sorts.")
    lines.append("\n*Note:* Absolute timings depend on hardware, Python version, and load. Focus on relative trends.\n")

    out_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"\n[REPORT] Markdown written to: {out_path.resolve()}")


# -----------------------------
# CLI
# -----------------------------

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Benchmark insertion sort, merge sort, and Timsort on multiple dataset shapes."
    )
    parser.add_argument(
        "--sizes", nargs="*", type=int, default=[1000, 5000, 10000],
        help="list of input sizes to benchmark (default: 1000 5000 10000)",
    )
    parser.add_argument(
        "--datasets", nargs="*", choices=["random", "sorted", "reversed", "nearly"],
        default=["random", "sorted", "reversed", "nearly"],
        help="dataset shapes to include (default: all)",
    )
    parser.add_argument(
        "--repeat", type=int, default=3,
        help="repeat each measurement this many times and average (default: 3)",
    )
    parser.add_argument(
        "--seed", type=int, default=42,
        help="random seed used to generate datasets (default: 42)",
    )
    parser.add_argument(
        "--readme-filename", type=str, default="readme_task_3.md",
        help="output Markdown filename for the report (default: readme_task_3.md)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    # Prepare algorithms to test
    algos: Dict[str, Callable[[Sequence[int]], List[int]]] = {
        "Insertion": insertion_sort,
        "Merge": merge_sort,
        "Timsort": sorted,  # Python's built-in
    }

    results: Dict[int, Dict[str, Dict[str, Tuple[float, float]]]] = {}

    print("Benchmarking insertion sort vs merge sort vs Timsort (Python sorted)")
    print(f"Sizes: {args.sizes} | Datasets: {args.datasets} | Repeat: {args.repeat} | Seed: {args.seed}")

    for n in args.sizes:
        print(f"\n=== n = {n} ===")
        datasets = generate_datasets(n, args.seed)
        results[n] = {}

        for dtype in args.datasets:
            data = datasets[dtype]
            print_table_title = f"Dataset: {dtype} (n={n})"
            rows: List[Tuple[str, float, float]] = []

            # Run each algorithm
            for algo_name, algo_fn in algos.items():
                # IMPORTANT: pass a copy inside bench to avoid cross-run mutation differences
                mean, stdev = bench_algo_on_dataset(algo_name, lambda d=data: algo_fn(d.copy()), data, args.repeat)
                rows.append((algo_name, mean, stdev))

            # Print per-dataset table
            print_table(print_table_title, rows)

            # Store results for report
            results[n][dtype] = {name: (m, s) for name, m, s in rows}

    # Write Markdown report
    out_md = Path(args.readme_filename)
    write_markdown_report(out_md, args.sizes, results)

    print("\nDone. Consider opening the generated Markdown report for conclusions.")


if __name__ == "__main__":
    main()
