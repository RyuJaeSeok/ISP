"""Run one reproducible Infinite-ISP tuning experiment."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from infinite_isp import InfiniteISP


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run Infinite-ISP with isolated config overrides."
    )
    parser.add_argument("--name", required=True, help="Unique experiment name")
    parser.add_argument("--config", required=True, type=Path, help="Base YAML config")
    parser.add_argument(
        "--raw-dir",
        type=Path,
        default=Path("in_frames/normal"),
        help="Directory containing the RAW file",
    )
    parser.add_argument(
        "--set",
        action="append",
        default=[],
        metavar="SECTION.KEY=VALUE",
        help="Override one YAML value; may be repeated",
    )
    return parser.parse_args()


def safe_name(value: str) -> str:
    allowed = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_"
    if not value or any(char not in allowed for char in value):
        raise ValueError("--name may contain only letters, numbers, '-' and '_'")
    return value


def resolve_from_root(path: Path) -> Path:
    return path if path.is_absolute() else ROOT / path


def apply_override(config: dict[str, Any], expression: str) -> tuple[str, Any, Any]:
    try:
        dotted_key, raw_value = expression.split("=", 1)
        section, key = dotted_key.split(".", 1)
    except ValueError as exc:
        raise ValueError(f"invalid override '{expression}'") from exc

    if section not in config or not isinstance(config[section], dict):
        raise KeyError(f"unknown config section '{section}'")
    if key not in config[section]:
        raise KeyError(f"unknown config key '{dotted_key}'")

    old_value = config[section][key]
    new_value = yaml.safe_load(raw_value)
    config[section][key] = new_value
    return dotted_key, old_value, new_value


def save_histogram(image_path: Path, destination: Path) -> None:
    image = plt.imread(image_path)
    figure, axis = plt.subplots(figsize=(9, 5))
    colors = ("red", "green", "blue")
    labels = ("R", "G", "B")
    for channel, (color, label) in enumerate(zip(colors, labels)):
        axis.hist(
            image[..., channel].ravel(),
            bins=256,
            range=(0, 1),
            color=color,
            alpha=0.45,
            label=label,
        )
    axis.set(title=image_path.name, xlabel="Normalized pixel value", ylabel="Count")
    axis.legend()
    figure.tight_layout()
    figure.savefig(destination, dpi=140)
    plt.close(figure)


def main() -> None:
    args = parse_args()
    name = safe_name(args.name)
    config_path = resolve_from_root(args.config)
    raw_dir = resolve_from_root(args.raw_dir)
    result_dir = ROOT / "study" / "results" / name

    if result_dir.exists():
        raise FileExistsError(
            f"{result_dir} already exists; use a new name to preserve the old result"
        )

    with config_path.open("r", encoding="utf-8") as stream:
        config = yaml.safe_load(stream)

    changes = []
    for expression in args.set:
        dotted_key, old_value, new_value = apply_override(config, expression)
        changes.append({"key": dotted_key, "before": old_value, "after": new_value})

    raw_path = raw_dir / config["platform"]["filename"]
    if not raw_path.is_file():
        raise FileNotFoundError(f"RAW file not found: {raw_path}")

    result_dir.mkdir(parents=True)
    generated_config = result_dir / "config.yml"
    with generated_config.open("w", encoding="utf-8") as stream:
        yaml.safe_dump(config, stream, sort_keys=False, allow_unicode=True)

    metadata = {
        "name": name,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "base_config": str(config_path.relative_to(ROOT)),
        "raw": str(raw_path.relative_to(ROOT)),
        "changes": changes,
    }
    with (result_dir / "metadata.json").open("w", encoding="utf-8") as stream:
        json.dump(metadata, stream, indent=2, ensure_ascii=False)

    isp = InfiniteISP(raw_dir, generated_config)
    isp.set_save_paths(result_dir)
    isp.execute()

    images = list((result_dir / "out_frames").glob("*.png"))
    if len(images) != 1:
        raise RuntimeError(f"expected one pipeline PNG, found {len(images)}")

    output_path = result_dir / "output.png"
    shutil.copy2(images[0], output_path)
    save_histogram(output_path, result_dir / "histogram.png")
    print(f"\nExperiment saved to: {result_dir.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
