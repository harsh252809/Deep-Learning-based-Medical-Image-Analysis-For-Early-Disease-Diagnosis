"""Adapter for IDRiD image-level diabetic-retinopathy grading labels."""

from __future__ import annotations

import csv
import re
from pathlib import Path

from src.data.common import DatasetBundle, ImageRecord, SUPPORTED_IMAGE_SUFFIXES

IDRID_CLASSES = ["No DR", "Mild NPDR", "Moderate NPDR", "Severe NPDR", "Proliferative DR"]


def _normalise_header(value: str) -> str:
    return re.sub(r"[^a-z0-9]", "", value.lower())


def load_idrid(root: str | Path) -> DatasetBundle:
    """Load official IDRiD grading CSVs and preserve their train/test split.

    IDRiD publishes 413 training and 103 test grading records. Image No is a
    de-identified serial name, not a documented patient identifier, so validation
    is carved from training with deterministic grade stratification.
    """
    root = Path(root)
    # IDRiD resets its serial image names in the official test partition, so
    # identical basenames can refer to distinct train/test images. Index each
    # official partition separately rather than treating that as a collision.
    images: dict[tuple[str, str], Path] = {}
    for image_path in root.rglob("*"):
        if not image_path.is_file() or image_path.suffix.lower() not in SUPPORTED_IMAGE_SUFFIXES:
            continue
        source_path = str(image_path).lower()
        if "training set" in source_path:
            image_split = "train"
        elif "testing set" in source_path:
            image_split = "test"
        else:
            continue
        key = (image_split, image_path.name.lower())
        if key in images:
            raise ValueError(f"Duplicate IDRiD image within the {image_split} partition")
        images[key] = image_path
    csv_files = sorted(root.rglob("*.csv"))
    grading_files: list[tuple[Path, str]] = []
    # Official IDRiD grading files use these column headers (with a
    # third, unused macular-edema risk column).
    required = {"imagename", "retinopathygrade"}
    for csv_path in csv_files:
        with csv_path.open("r", newline="", encoding="utf-8-sig") as stream:
            headers = next(csv.reader(stream), [])
        normalized = {_normalise_header(name) for name in headers}
        if required.issubset(normalized):
            source = (str(csv_path) + " " + csv_path.parent.name).lower()
            if "train" in source:
                split = "train"
            elif "test" in source:
                split = "test"
            else:
                continue
            grading_files.append((csv_path, split))
    if not grading_files or {split for _, split in grading_files} != {"train", "test"}:
        raise FileNotFoundError(
            f"Could not find both official IDRiD grading label CSVs under {root}"
        )

    records: list[ImageRecord] = []
    missing: list[str] = []
    seen: set[str] = set()
    for csv_path, split in grading_files:
        with csv_path.open("r", newline="", encoding="utf-8-sig") as stream:
            reader = csv.DictReader(stream)
            headers = {_normalise_header(name): name for name in (reader.fieldnames or [])}
            image_col, grade_col = headers["imagename"], headers["retinopathygrade"]
            for row in reader:
                image_key = (row.get(image_col) or "").strip()
                grade_text = (row.get(grade_col) or "").strip()
                if not image_key or not grade_text:
                    missing.append("<empty IDRiD label row>")
                    continue
                try:
                    grade = int(float(grade_text))
                except ValueError as exc:
                    raise ValueError(f"Invalid IDRiD DR grade value in {csv_path.name}") from exc
                if grade not in range(5):
                    raise ValueError(f"IDRiD DR grade must be 0-4 in {csv_path.name}")
                image_name = Path(image_key).name.lower()
                path = images.get((split, image_name))
                if path is None:
                    stem = Path(image_key).stem.lower()
                    path = next(
                        (candidate for (partition, name), candidate in images.items()
                         if partition == split and Path(name).stem.lower() == stem),
                        None,
                    )
                if path is None:
                    missing.append(image_key)
                    continue
                resolved = str(path.resolve())
                if resolved in seen:
                    raise ValueError("IDRiD image appears more than once in grading labels")
                seen.add(resolved)
                records.append(ImageRecord(path=path, target=grade, split_name=split))

    counts = {name: sum(record.split_name == name for record in records) for name in ("train", "test")}
    if counts["train"] == 0 or counts["test"] == 0:
        raise ValueError("IDRiD must provide non-empty official train and test partitions")
    return DatasetBundle(
        task="idrid_retinopathy",
        task_type="multiclass",
        classes=IDRID_CLASSES,
        records=records,
        missing_files=missing,
        metadata={
            "metadata_file": "; ".join(path.name for path, _ in grading_files),
            "source": "IDRiD Disease Grading (CC BY 4.0; Zenodo mirror of IEEE DataPort release)",
        },
    )
