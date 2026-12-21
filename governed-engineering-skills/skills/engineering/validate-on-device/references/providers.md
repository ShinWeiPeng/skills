# Operating-system evidence providers

Read this only when a claim is about scheduling, CPU, memory, I/O or network behaviour of an application running on Windows or Linux. Application logs prove what the program did; only the operating system's own trace proves how it was scheduled and what resources it used.

## Windows: ETW with WPR

Recording needs an elevated prompt, so ask the user first.

```powershell
wpr -start CPU -start DiskIO -filemode
# run the workload for a bounded time
wpr -stop artifacts\validation\<run>\trace.etl
```

Open the `.etl` in Windows Performance Analyzer, or export the tables you need with `wpaexporter`, and quote the numbers that decide the criterion. Keep `-start` and `-stop` in one script so a trace is never left running.

## Linux: perf and ftrace

```bash
perf sched record -o artifacts/validation/<run>/perf.data -- <workload>
perf sched latency -i artifacts/validation/<run>/perf.data
perf script -i artifacts/validation/<run>/perf.data > artifacts/validation/<run>/perf.txt
```

Check perf's lost-event count: a trace that lost events cannot prove a scheduling claim, so the verdict is `BLOCKED`.

## Rules

- Bound every trace by time and file size, and stop it even when the workload fails.
- Mark the start and end of the workload in the application log with a run ID, so the trace and the log can be matched.
- When the trace is missing or incomplete, the verdict for that criterion is `BLOCKED`; never fall back to the application log for a resource claim.
