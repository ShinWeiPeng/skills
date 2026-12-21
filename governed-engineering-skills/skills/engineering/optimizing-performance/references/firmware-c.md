# C/C++ firmware checklist

Only the items that are easy to forget. Check the ones that matter for the module's goal.

## Copies

- `memcpy` of a whole buffer between layers (driver → service → protocol). Pass a pointer and hand over ownership, or fill the final buffer in place.
- A struct passed or returned by value in a hot path. Pass a `const` pointer.
- A ring buffer drained into a temporary buffer before parsing. Parse in place, handling the wrap.
- `snprintf` or `printf` formatting inside a periodic loop. Format only when the result is sent, or send raw values.

## Cache

Applies to cores with a data or instruction cache (for example Cortex-M7, Cortex-A, ESP32 flash and PSRAM cache).

- Keep the data a hot loop touches contiguous; an array of structs walked for one field wastes cache lines.
- DMA buffers: align to the cache line and clean before transmit, invalidate after receive, or place them in non-cacheable memory.
- Code that must run on time from flash can stall on a cache miss: place it in IRAM, ITCM or RAM.

## Multi-core

- Pin each task to a core on purpose; an unpinned task migrates and loses its cache.
- **false sharing**: counters or flags written by different cores in the same cache line. Pad or align each one to its own line.
- Every cross-core queue or shared variable is a cost: batch the data or give each core its own copy and merge.

## Lock

- Keep each lock's hold time short and bounded. No blocking call, allocation or logging while holding it.
- **priority inversion**: protect shared data with a mutex that has priority inheritance (in FreeRTOS a mutex, not a binary semaphore).
- Take locks in one fixed order everywhere.
- In an ISR, use only ISR-safe calls; prefer a queue, a task notification or an atomic over a lock.
- ESP32 critical sections (`portENTER_CRITICAL`) disable interrupts on that core: keep them to a few instructions.

## Allocation and waiting

- No `malloc` or `new` in an ISR or a control loop: use static buffers or fixed pools.
- A save-CPU module waits on an interrupt, timer or notification; it never polls in a loop with a short delay.

## Measure

- **Time**: the cycle counter (DWT `CYCCNT` on Cortex-M3 and later, `esp_cpu_get_cycle_count()` on ESP32), or toggle a GPIO and read it with a logic analyzer. A serial log inside the measured path changes the timing: log after the window.
- **worst case**: record the maximum over at least 1000 iterations; jitter is the maximum minus the minimum period.
- **CPU load**: FreeRTOS run-time statistics (`configGENERATE_RUN_TIME_STATS`, `vTaskGetRunTimeStats`) or an idle-task counter, over a fixed window (for example 10 s), several windows, per task.
- **RAM**: heap low-water mark (`xPortGetMinimumEverFreeHeapSize`, `heap_caps_get_minimum_free_size`), stack high-water marks (`uxTaskGetStackHighWaterMark`), static use from the linker map file.
