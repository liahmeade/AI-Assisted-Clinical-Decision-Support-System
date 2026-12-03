import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_FILE = PROJECT_ROOT / "results/graphs/baseline/performance_metrics.csv"
OUTPUT_DIR = PROJECT_ROOT / "results/graphs/baseline/"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATA_FILE)

# Response time
plt.figure(figsize=(10, 6))
plt.plot(df["concurrent_users"], df["average_response_time_ms"],
         marker="o", label="Average")
plt.plot(df["concurrent_users"], df["p95_response_time_ms"],
         marker="o", label="P95")
plt.xlabel("Concurrent Users")
plt.ylabel("Response Time (ms)")
plt.title("Baseline Response Time")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "response_time.png", dpi=300)
plt.close()

# Throughput
plt.figure(figsize=(10, 6))
plt.plot(df["concurrent_users"], df["requests_per_second"],
         marker="o")
plt.xlabel("Concurrent Users")
plt.ylabel("Requests per Second")
plt.title("Baseline Throughput")
plt.grid(True)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "throughput.png", dpi=300)
plt.close()

# Failure rate
plt.figure(figsize=(10, 6))
plt.plot(df["concurrent_users"], df["failure_rate_pct"],
         marker="o")
plt.xlabel("Concurrent Users")
plt.ylabel("Failure Rate (%)")
plt.title("Baseline Failure Rate")
plt.grid(True)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "failure_rate.png", dpi=300)
plt.close()

print("Baseline graphs generated successfully.")
