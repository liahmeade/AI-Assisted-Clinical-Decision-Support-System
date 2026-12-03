import csv
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "results" / "raw"
OUTPUT_FILE = PROJECT_ROOT / "results" / "processed" / "performance_metrics.csv"

USER_LEVELS = [10, 25, 50, 100, 200]

# Locust columns to extract
METRICS = {
    "Request Count": "request_count",
    "Failure Count": "failure_count",
    "Median Response Time": "median_response_time_ms",
    "Average Response Time": "average_response_time_ms",
    "Min Response Time": "min_response_time_ms",
    "Max Response Time": "max_response_time_ms",
    "90%": "p90_response_time_ms",
    "95%": "p95_response_time_ms",
    "99%": "p99_response_time_ms",
    "Requests/s": "requests_per_second",
    "Failures/s": "failures_per_second",
}


def process_results():
    results = []

    for users in USER_LEVELS:
        file_path = RAW_DIR / f"locust_{users}_users_stats.csv"

        if not file_path.exists():
            raise FileNotFoundError(f"Missing file: {file_path}")

        with open(file_path, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)

            # Only analyze the actual clinical input endpoint.
            endpoint_row = next(
                (row for row in reader if row["Name"] == "/input/"),
                None
            )

        if endpoint_row is None:
            raise ValueError(f"/input/ results not found in {file_path}")

        metrics = {"concurrent_users": users}

        for source_column, output_column in METRICS.items():
            metrics[output_column] = float(endpoint_row[source_column])

        request_count = metrics["request_count"]
        failure_count = metrics["failure_count"]

        metrics["failure_rate_pct"] = (
            (failure_count / request_count) * 100
            if request_count else 0
        )

        # Keep request counts as integers.
        metrics["request_count"] = int(request_count)
        metrics["failure_count"] = int(failure_count)

        results.append(metrics)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)

    print(f"Metrics saved to: {OUTPUT_FILE}")
    print(f"Processed {len(results)} load tests.")

    for result in results:
        print(
            f'{result["concurrent_users"]} users: '
            f'{result["request_count"]} requests, '
            f'{result["average_response_time_ms"]:.2f} ms average, '
            f'{result["p95_response_time_ms"]:.2f} ms p95, '
            f'{result["failure_rate_pct"]:.2f}% failures'
        )


if __name__ == "__main__":
    process_results()
