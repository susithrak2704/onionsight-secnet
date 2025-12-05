import json
import pandas as pd
from datetime import datetime

TOPOLOGY_FILE = "data/topology.json"
FLOWS_FILE = "data/flows.csv"
CIRCUITS_FILE = "data/circuit_events.json"
RESULTS_FILE = "results/results.json"

# --------------------
# Load data
# --------------------
def load_data():
    with open(TOPOLOGY_FILE, "r") as f:
        topology = json.load(f)
    with open(CIRCUITS_FILE, "r") as f:
        circuits = json.load(f)
    flows = pd.read_csv(FLOWS_FILE)

    # Convert timestamps to datetime
    flows["timestamp"] = pd.to_datetime(flows["timestamp"])

    return topology, circuits, flows


# --------------------
# Simple scoring functions
# --------------------
def time_score(ingress_time, egress_time):
    diff = abs((egress_time - ingress_time).total_seconds())
    if diff < 1:
        return 1.0
    elif diff < 2:
        return 0.7
    elif diff < 4:
        return 0.4
    else:
        return 0.0


def packet_score(p1, p2):
    return 1.0 if p1 == p2 else 0.0


def path_score(ingress_ip, exit_ip, circuits):
    # If there exists a circuit with the same Guard and Exit pair → valid
    for c in circuits:
        if c["guard"] == ingress_ip and c["exit"] == exit_ip:
            return 1.0
    return 0.0


# --------------------
# Core correlation function
# --------------------
def correlate(topology, circuits, flows):
    ingress_flows = flows[flows["node_role"] == "Ingress"]
    egress_flows = flows[flows["node_role"] == "Egress"]

    results = []

    for _, egress in egress_flows.iterrows():

        egress_time = egress["timestamp"]
        egress_packet = egress["packet_size"]
        exit_ip = egress["node_ip"]

        candidate_scores = []

        for _, ingress in ingress_flows.iterrows():

            ingress_time = ingress["timestamp"]
            ingress_packet = ingress["packet_size"]
            ingress_ip = ingress["node_ip"]

            # Compute individual scores
            t_score = time_score(ingress_time, egress_time)
            p_score = packet_score(ingress_packet, egress_packet)
            path_s = path_score(ingress_ip, exit_ip, circuits)

            final_score = (0.5 * t_score) + (0.3 * p_score) + (0.2 * path_s)

            if final_score > 0:
                candidate_scores.append({
                    "ingress_ip": ingress_ip,
                    "time_score": t_score,
                    "packet_score": p_score,
                    "path_score": path_s,
                    "final_score": final_score
                })

        # Sort candidates by score (descending)
        candidate_scores.sort(key=lambda x: x["final_score"], reverse=True)

        results.append({
            "egress_ip": exit_ip,
            "egress_time": str(egress_time),
            "packet_size": egress_packet,
            "top_candidates": candidate_scores[:5]
        })

    return results


# --------------------
# Save results
# --------------------
def save_results(results):
    with open(RESULTS_FILE, "w") as f:
        json.dump(results, f, indent=4)
    print(f"[✔] Saved correlation results to {RESULTS_FILE}")


if __name__ == "__main__":
    results = []   # final list

    print("[✔] Running correlation engine...")

    flows = load_flows()
    circuits = load_circuits()

    # Example simple processing — your logic may differ
    for e in flows:
        if e["node_role"] == "Egress":
            results.append({
                "egress_ip": e["node_ip"],
                "egress_time": e["timestamp"],
                "packet_size": e["packet_size"],
                "top_candidates": [
                    {
                        "ingress_ip": e["node_ip"],  # placeholder
                        "final_score": 1.0
                    }
                ]
            })

    # Save to results folder
    with open("../results/results.json", "w") as f:
        json.dump(results, f, indent=4)

    print("[✔] Saved results.json successfully!")
