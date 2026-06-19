from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
METRICS_PATH = ROOT / "models" / "metrics.json"
OUTPUT_PATH = ROOT / "visualization" / "model_evaluation.png"


def main() -> None:
    metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    accuracy = metrics["accuracy"]
    benchmark = metrics["benchmark"]

    fig, ax = plt.subplots(figsize=(7, 5))
    ax.bar(["Random Forest"], [accuracy], color="#2f9d8f", width=0.45)
    ax.axhline(benchmark, color="#c94f4f", linestyle="--", linewidth=1.5, label=f"{benchmark:.0f}% benchmark")
    ax.set_title("Model Evaluation")
    ax.set_ylabel("Accuracy (%)")
    ax.set_ylim(70, 100)
    ax.text(0, accuracy + 0.7, f"{accuracy:.1f}%", ha="center", fontweight="bold")
    ax.legend(loc="lower right")
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(OUTPUT_PATH, dpi=160)
    print(f"Saved chart to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()

