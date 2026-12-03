import csv
from pathlib import Path

import matplotlib.pyplot as plt

PROJECT_ROOT = Path(__file__).resolve().parent.parent
INPUT_FILE = PROJECT_ROOT / "results" / "processed" / "performance_metrics.csv"
OUTPUT_DIR = PROJECT_ROOT / "results" / "graphs"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def load_metrics():
    with open(INPUT_FILE, "r", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def save_graph(filename):
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / filename, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Saved: {OUTPUT_DIR / filename}")


def generate_response_time_graph(data):
    users = [int(row["concurrent_users"]) for row in data]
    average = [float(row["average_response_time_ms"]) for row in data]
    p95 = [float(row["p95_response_time_ms"]) for row in data]

    plt.figure(figsize=(9, 6))
    plt.plot(users, average, marker="o", label="Average response time")
    plt.plot(users, p95, marker="s", label="95th percentile response time")

    plt.title("Response Time vs. Concurrent Users")
    plt.xlabel("Concurrent Users")
    plt.ylabel("Response Time (ms)")
    plt.xticks(users)
    plt.grid(True, alpha=0.3)
    plt.legend()

    save_graph("response_time.png")


def generate_throughput_graph(data):
    users = [int(row["concurrent_users"]) for row in data]
    throughput = [float(row["requests_per_second"]) for row in data]

    plt.figure(figsize=(9, 6))
    plt.plot(users, throughput, marker="o")

    plt.title("Throughput vs. Concurrent Users")
    plt.xlabel("Concurrent Users")
    plt.ylabel("Requests per Second")
    plt.xticks(users)
    plt.grid(True, alpha=0.3)

    save_graph("throughput.png")


def generate_failure_rate_graph(data):
    users = [int(row["concurrent_users"]) for row in data]
    failure_rates = [float(row["failure_rate_pct"]) for row in data]

    plt.figure(figsize=(9, 6))
    plt.plot(users, failure_rates, marker="o")

    plt.title("Failure Rate vs. Concurrent Users")
    plt.xlabel("Concurrent Users")
    plt.ylabel("Failure Rate (%)")
    plt.xticks(users)
    plt.grid(True, alpha=0.3)

    save_graph("failure_rate.png")


def main():
    data = load_metrics()

    generate_response_time_graph(data)
    generate_throughput_graph(data)
    generate_failure_rate_graph(data)

    print("\nAll graphs generated successfully.")


if __name__ == "__main__":
    main()
