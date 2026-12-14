# Investigate a slowdown

Start with a player-visible symptom and a reproducible workload. Identify the target hardware, OS, browser or runtime, production build digest, engine and templates, renderer, viewport, refresh and power settings. Pin input, seed, object count and starting state. Check equal completed work and final state. A simulation tick and a presented frame measure different things. Reject comparisons across devices or uncontrolled scenarios.

Measure cold start separately. Warm up at the same state and capture multiple alternating baseline and candidate runs. Report sample size, frame interval p50, p95, p99 and peak in milliseconds, memory source, units, peak and change across cycles. Distinguish process memory from allocations. Unavailable required metrics block a conclusion. A spike alone cannot establish a leak.

Set limits before scoring. Bind policy to baseline identity and target. Diagnose one contributor with the profiler, test an isolated change and repeat the same route. A repair must remove the measured regression and preserve gameplay. Keep instrumentation outside the shipped build or label diagnostic builds separately. For compatible project reports see the installed performance comparison command. Preserve failures and residual limitations.
