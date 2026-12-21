# Python checklist

Only the items that are easy to forget. Check the ones that matter for the module's goal.

## Copies in numpy

- Basic slicing returns a **view**; fancy indexing and boolean masks return a **copy**. Check with `np.shares_memory(a, b)`.
- `astype` copies unless you pass `copy=False` and the dtype already matches.
- Use in-place operations (`a += b`, `np.add(a, b, out=a)`) on large arrays instead of creating a new array each step.
- `float32` instead of `float64` halves RAM where the precision is enough.

## Loading and intermediates

- Load large data in chunks, or memory-map it (`np.load(path, mmap_mode="r")`, `np.memmap`).
- Delete large intermediates as soon as they are used (`del`), and prefer generators over lists of arrays.

## Multiple processes

- Every argument and result sent to a worker is pickled: a large array is copied once per task and held once per worker. Put it in `multiprocessing.shared_memory` or a memmap and pass its name and indices.
- On Windows workers start with spawn: they re-import the main module, so guard the entry point with `if __name__ == "__main__":`.
- Give each worker a chunk of work large enough to amortize the start and transfer cost.
- Use no more workers than physical cores, and set `OMP_NUM_THREADS=1` (and the MKL or OpenBLAS equivalent) in workers, or BLAS threads oversubscribe the cores.

## GIL

- Threads do not speed up pure-Python CPU-bound code because of the GIL; use processes.
- Many numpy and scipy operations release the GIL, so threads can help when the work is inside them.

## Measure

- **Time**: `time.perf_counter()` around the work; one warm-up run excluded, then several runs, report the median.
- **peak RAM**: `tracemalloc.start()` then `tracemalloc.get_traced_memory()` gives the peak of Python and numpy allocations; for the whole process, sample `psutil.Process().memory_info().rss` and take the maximum. With workers, add up every process.
- **speedup**: time with 1 worker divided by time with N workers on the same input; report N and the number of physical cores.
