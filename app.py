from flask import Flask, jsonify, render_template, request
from scheduler.algorithms import (
    simulate_fcfs,
    simulate_priority_non_preemptive,
    simulate_priority_preemptive,
    simulate_rr,
    simulate_sjf,
    simulate_srtf,
)

app = Flask(__name__)

ALGORITHMS = {
    "FCFS": simulate_fcfs,
    "SJF": simulate_sjf,
    "SRTF": simulate_srtf,
    "PRIORITY_NP": simulate_priority_non_preemptive,
    "PRIORITY_P": simulate_priority_preemptive,
}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/simulate", methods=["POST"])
def simulate():
    data = request.get_json(silent=True) or {}
    algo = data.get("algorithm")
    processes = data.get("processes", [])
    quantum = int(data.get("quantum", 2))

    if not processes:
        return jsonify({"error": "At least one process is required"}), 400

    if algo == "RR":
        output = simulate_rr(processes, quantum)
    elif algo in ALGORITHMS:
        output = ALGORITHMS[algo](processes)
    else:
        return jsonify({"error": f"Unsupported algorithm: {algo}"}), 400

    # Include system averages for convenience
    n = len(output["metrics"])
    output["averages"] = {
        "avg_tat": round(sum(m["tat"] for m in output["metrics"]) / n, 2),
        "avg_wt": round(sum(m["wt"] for m in output["metrics"]) / n, 2),
    }
    return jsonify(output)


if __name__ == "__main__":
    app.run(debug=True)