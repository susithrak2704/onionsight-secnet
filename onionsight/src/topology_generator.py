import json
import random
import uuid

def generate_topology(num_nodes=200):
    roles = ["Guard", "Middle", "Exit"]
    topology = []

    for i in range(num_nodes):
        node = {
            "node_id": str(uuid.uuid4()),          # unique synthetic fingerprint
            "role": random.choices(roles, weights=[0.25, 0.50, 0.25])[0],
            "ip": f"10.{random.randint(0,255)}.{random.randint(0,255)}.{random.randint(1,254)}",
            "bandwidth": random.randint(20, 500),  # synthetic Mbps
            "flags": {
                "Running": bool(random.getrandbits(1)),
                "Stable": bool(random.getrandbits(1)),
                "Fast": bool(random.getrandbits(1))
            }
        }
        topology.append(node)

    return topology


def save_topology(file_path="data/topology.json"):
    topology = generate_topology()
    with open(file_path, "w") as f:
        json.dump(topology, f, indent=4)
    print(f"[✔] topology.json created successfully at {file_path}")


if __name__ == "__main__":
    save_topology()
