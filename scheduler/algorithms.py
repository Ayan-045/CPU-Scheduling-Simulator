from collections import deque
import copy
import heapq


def _build_metric(proc, completion_time):
    tat = completion_time - proc["arrival"]
    wt = tat - proc["burst"]
    return {
        "pid": proc["pid"],
        "arrival": proc["arrival"],
        "burst": proc["burst"],
        "priority": proc.get("priority", 0),
        "completion": completion_time,
        "tat": tat,
        "wt": wt,
    }


def _append_gantt(gantt, pid, start, end):
    if end <= start:
        return
    # Merge adjacent blocks for the same process to keep the Gantt chart clean
    if gantt and gantt[-1]["pid"] == pid and gantt[-1]["end"] == start:
        gantt[-1]["end"] = end
    else:
        gantt.append({"pid": pid, "start": start, "end": end})


def simulate_fcfs(processes):
    procs = sorted(copy.deepcopy(processes), key=lambda p: (p["arrival"], p["pid"]))
    current_time = 0
    gantt = []
    results = []

    for p in procs:
        if current_time < p["arrival"]:
            _append_gantt(gantt, "IDLE", current_time, p["arrival"])
            current_time = p["arrival"]

        start = current_time
        end = start + p["burst"]
        _append_gantt(gantt, p["pid"], start, end)
        results.append(_build_metric(p, end))
        current_time = end

    return {"gantt": gantt, "metrics": results}


def simulate_sjf(processes):
    """Non-preemptive Shortest Job First (breaks ties by arrival, then pid)."""
    procs = copy.deepcopy(processes)
    for idx, p in enumerate(procs):
        p["_idx"] = idx

    n = len(procs)
    current_time = 0
    completed = 0
    gantt = []
    results = []
    ready = []  # (burst, arrival, _idx, proc)
    idx_order = sorted(procs, key=lambda p: (p["arrival"], p["_idx"]))
    ptr = 0

    while completed < n:
        while ptr < n and idx_order[ptr]["arrival"] <= current_time:
            p = idx_order[ptr]
            heapq.heappush(ready, (p["burst"], p["arrival"], p["_idx"], p))
            ptr += 1

        if not ready:
            next_arrival = idx_order[ptr]["arrival"]
            _append_gantt(gantt, "IDLE", current_time, next_arrival)
            current_time = next_arrival
            continue

        burst, _, _, curr = heapq.heappop(ready)
        start = current_time
        end = start + burst
        _append_gantt(gantt, curr["pid"], start, end)
        results.append(_build_metric(curr, end))
        current_time = end
        completed += 1

    return {"gantt": gantt, "metrics": results}


def simulate_srtf(processes):
    """Preemptive Shortest Job First / Shortest Remaining Time First."""
    procs = copy.deepcopy(processes)
    for idx, p in enumerate(procs):
        p["remaining"] = p["burst"]
        p["_idx"] = idx

    n = len(procs)
    current_time = 0
    completed = 0
    gantt = []
    results = []
    ready = []  # (remaining, arrival, _idx, proc)
    arrivals = sorted(procs, key=lambda p: (p["arrival"], p["_idx"]))
    ptr = 0

    while completed < n:
        while ptr < n and arrivals[ptr]["arrival"] <= current_time:
            p = arrivals[ptr]
            heapq.heappush(ready, (p["remaining"], p["arrival"], p["_idx"], p))
            ptr += 1

        if not ready:
            next_arrival = arrivals[ptr]["arrival"]
            _append_gantt(gantt, "IDLE", current_time, next_arrival)
            current_time = next_arrival
            continue

        rem, _, _, curr = heapq.heappop(ready)
        next_event_time = arrivals[ptr]["arrival"] if ptr < n else current_time + rem
        run_duration = min(rem, max(0, next_event_time - current_time))

        if run_duration == 0:
            run_duration = 1

        start = current_time
        end = start + run_duration
        _append_gantt(gantt, curr["pid"], start, end)
        current_time = end
        curr["remaining"] -= run_duration

        while ptr < n and arrivals[ptr]["arrival"] <= current_time:
            p = arrivals[ptr]
            heapq.heappush(ready, (p["remaining"], p["arrival"], p["_idx"], p))
            ptr += 1

        if curr["remaining"] > 0:
            heapq.heappush(ready, (curr["remaining"], curr["arrival"], curr["_idx"], curr))
        else:
            results.append(_build_metric(curr, current_time))
            completed += 1

    return {"gantt": gantt, "metrics": results}


def simulate_priority_non_preemptive(processes):
    """Non-preemptive Priority Scheduling (lower priority number = higher priority)."""
    procs = copy.deepcopy(processes)
    for idx, p in enumerate(procs):
        p.setdefault("priority", 0)
        p["_idx"] = idx

    n = len(procs)
    current_time = 0
    completed = 0
    gantt = []
    results = []
    ready = []  # (priority, arrival, _idx, proc)
    arrivals = sorted(procs, key=lambda p: (p["arrival"], p["_idx"]))
    ptr = 0

    while completed < n:
        while ptr < n and arrivals[ptr]["arrival"] <= current_time:
            p = arrivals[ptr]
            heapq.heappush(ready, (p["priority"], p["arrival"], p["_idx"], p))
            ptr += 1

        if not ready:
            next_arrival = arrivals[ptr]["arrival"]
            _append_gantt(gantt, "IDLE", current_time, next_arrival)
            current_time = next_arrival
            continue

        _, _, _, curr = heapq.heappop(ready)
        start = current_time
        end = start + curr["burst"]
        _append_gantt(gantt, curr["pid"], start, end)
        results.append(_build_metric(curr, end))
        current_time = end
        completed += 1

    return {"gantt": gantt, "metrics": results}


def simulate_priority_preemptive(processes):
    """Preemptive Priority Scheduling (lower priority number = higher priority)."""
    procs = copy.deepcopy(processes)
    for idx, p in enumerate(procs):
        p.setdefault("priority", 0)
        p["remaining"] = p["burst"]
        p["_idx"] = idx

    n = len(procs)
    current_time = 0
    completed = 0
    gantt = []
    results = []
    ready = []  # (priority, arrival, _idx, proc)
    arrivals = sorted(procs, key=lambda p: (p["arrival"], p["_idx"]))
    ptr = 0

    while completed < n:
        while ptr < n and arrivals[ptr]["arrival"] <= current_time:
            p = arrivals[ptr]
            heapq.heappush(ready, (p["priority"], p["arrival"], p["_idx"], p))
            ptr += 1

        if not ready:
            next_arrival = arrivals[ptr]["arrival"]
            _append_gantt(gantt, "IDLE", current_time, next_arrival)
            current_time = next_arrival
            continue

        prio, _, _, curr = heapq.heappop(ready)
        next_event_time = arrivals[ptr]["arrival"] if ptr < n else current_time + curr["remaining"]
        run_duration = min(curr["remaining"], max(1, next_event_time - current_time))

        start = current_time
        end = start + run_duration
        _append_gantt(gantt, curr["pid"], start, end)
        current_time = end
        curr["remaining"] -= run_duration

        while ptr < n and arrivals[ptr]["arrival"] <= current_time:
            p = arrivals[ptr]
            heapq.heappush(ready, (p["priority"], p["arrival"], p["_idx"], p))
            ptr += 1

        if curr["remaining"] > 0:
            heapq.heappush(ready, (prio, curr["arrival"], curr["_idx"], curr))
        else:
            results.append(_build_metric(curr, current_time))
            completed += 1

    return {"gantt": gantt, "metrics": results}


def simulate_rr(processes, quantum):
    """Round Robin with configurable time quantum."""
    quantum = max(1, int(quantum))
    procs = sorted(copy.deepcopy(processes), key=lambda p: (p["arrival"], p["pid"]))
    for p in procs:
        p["remaining"] = p["burst"]

    n = len(procs)
    current_time = 0
    completed = 0
    queue = deque()
    gantt = []
    results = []
    idx = 0

    while completed < n:
        while idx < n and procs[idx]["arrival"] <= current_time:
            queue.append(procs[idx])
            idx += 1

        if not queue:
            next_arrival = procs[idx]["arrival"]
            _append_gantt(gantt, "IDLE", current_time, next_arrival)
            current_time = next_arrival
            continue

        curr = queue.popleft()
        exec_time = min(curr["remaining"], quantum)
        _append_gantt(gantt, curr["pid"], current_time, current_time + exec_time)

        current_time += exec_time
        curr["remaining"] -= exec_time

        while idx < n and procs[idx]["arrival"] <= current_time:
            queue.append(procs[idx])
            idx += 1

        if curr["remaining"] > 0:
            queue.append(curr)
        else:
            completed += 1
            results.append(_build_metric(curr, current_time))

    return {"gantt": gantt, "metrics": results}