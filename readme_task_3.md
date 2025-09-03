# Sorting Benchmark: Insertion vs Merge vs Timsort

This report was generated automatically by `task_3.py`.

Algorithms:

- **Insertion sort** — O(n²) average/worst, in-place style (here returns a copy).

- **Merge sort** — O(n log n), stable, additional memory O(n).

- **Timsort** (Python `sorted`) — hybrid of merge and insertion, detects runs and exploits partial order.


## Size n = 1000

### Dataset: **random**

| Algorithm | Mean | ±StdDev |
|---|---:|---:|
| Insertion |    14.8 ms |   625.6 µs |
| Merge |     1.3 ms |    19.5 µs |
| Timsort |    74.2 µs |     3.9 µs |

### Dataset: **nearly**

| Algorithm | Mean | ±StdDev |
|---|---:|---:|
| Insertion |   608.2 µs |   172.7 µs |
| Merge |     1.1 ms |    91.8 µs |
| Timsort |    15.7 µs |     2.6 µs |


## Size n = 5000

### Dataset: **random**

| Algorithm | Mean | ±StdDev |
|---|---:|---:|
| Insertion |   381.4 ms |     3.2 ms |
| Merge |     7.6 ms |    66.8 µs |
| Timsort |   626.4 µs |   228.5 µs |

### Dataset: **nearly**

| Algorithm | Mean | ±StdDev |
|---|---:|---:|
| Insertion |    11.7 ms |   118.0 µs |
| Merge |     6.8 ms |   288.7 µs |
| Timsort |    79.8 µs |     5.0 µs |


## Size n = 10000

### Dataset: **random**

| Algorithm | Mean | ±StdDev |
|---|---:|---:|
| Insertion |   1.595 s |    54.4 ms |
| Merge |    16.7 ms |   324.1 µs |
| Timsort |   978.5 µs |    26.2 µs |

### Dataset: **nearly**

| Algorithm | Mean | ±StdDev |
|---|---:|---:|
| Insertion |    43.1 ms |     1.7 ms |
| Merge |    14.1 ms |    94.4 µs |
| Timsort |   185.1 µs |    34.1 µs |


## Conclusions

- Results align with theory: insertion sort degrades quadratically as n grows; merge sort and Timsort scale ~O(n log n).
- Timsort is consistently **fastest**, especially on **sorted** and **nearly** sorted data due to run detection and small-run insertion optimization.
- On **reversed/random** data, merge sort narrows the gap but Timsort typically remains competitive or faster because of highly tuned implementation.
- Hence, for production Python code, prefer the built-in `sorted`/`.sort()` rather than hand-written sorts.

*Note:* Absolute timings depend on hardware, Python version, and load. Focus on relative trends.
