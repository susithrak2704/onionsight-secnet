import json
import random
import uuid
import pandas as pd
from datetime import datetime, timedelta

TOPOLOGY_FILE = "data/topology.json"
FLOWS_FILE = "data/flows.csv"
CIRCUITS_FILE = "data/circuit_events.json"

# -----------------------------------
# Load synthetic topology
# -----------------------------------
def load_topology():
    with open(TOPOLOGY_FILE, "r") as f:
        return json.load(f)

# -----------------------------------
# Build a synthetic circuit: Guard → Middle → Exit
# -----------------------------------
def generate_circuit(topology):
    guards = [n for n in topology if n["role"] == "Guard"]
    middles = [n for n in topology if n["role"] == "Middle"]
    exits = [n for n in topology if n["role"] == "Exit"]

    guard = random.choice(guards)
    middle = random.choice(middles)
    exit_node = random.choice(exits)

    circuit_id = str(uuid.uuid4())

    return {
        "circuit_id": circuit_id,
        "guard": guard,
        "middle": middle,
        "exit": exit_node
    }

# -----------------------------------
# Generate flows for one circuit
# -----------------------------------
def generate_flows_for_circuit(circuit, start_time, num_events=10):
    flows = []
    current_time = start_time

    for _ in range(num_events):

        packet_size = random.randint(200, 1500)
        packet_count = random.randint(1, 6)

        # --- Ingress event at Guard ---
        flows.append({
            "timestamp": current_time.isoformat(),
            "node_role": "Ingress",
            "node_ip": circuit["guard"]["ip"],
            "packet_size": packet_size,
            "packet_count": packet_count,
            "circuit_id": circuit["circuit_id"]
        })

        # small delay (0.2s to 1s)
        current_time += timedelta(seconds=random.uniform(0.2, 1.0))

        # --- Egress event at Exit ---
        flows.append({
            "timestamp": current_time.isoformat(),
            "node_role": "Egress",
            "node_ip": circuit["exit"]["ip"],
            "packet_size": packet_size,
            "packet_count": packet_count,
            "circuit_id": circuit["circuit_id"]
        })

        # increase time for next interaction
        current_time += timedelta(seconds=random.uniform(0.5, 2.0))

    return flows


# -----------------------------------
# MAIN FUNCTION
# -----------------------------------
def generate_data(num_circuits=30):
    topology = load_topology()

    all_flows = []
    circuit_events = []

    base_time = datetime.now()

    for _ in range(num_circuits):
        circuit = generate_circuit(topology)
        circuit_events.append({
            "circuit_id": circuit["circuit_id"],
            "guard": circuit["guard"]["ip"],
            "middle": circuit["middle"]["ip"],
            "exit": circuit["exit"]["ip"]
        })

        flows = generate_flows_for_circuit(circuit, base_time)
        all_flows.extend(flows)

        # Add spacing between circuits
        base_time += timedelta(seconds=random.uniform(5, 12))

    # Save flows.csv
    df = pd.DataFrame(all_flows)
    df.to_csv(FLOWS_FILE, index=False)

    # Save circuit_events.json
    with open(CIRCUITS_FILE, "w") as f:
        json.dump(circuit_events, f, indent=4)

    print("[✔] Generated flows.csv and circuit_events.json successfully!")


if __name__ == "__main__":
    generate_data()
