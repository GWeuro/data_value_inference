#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import tempfile
import urllib.request
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import BinaryIO


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "backend"))

from app.modeling.governance import ArtifactRecord, GovernanceCatalog, GovernanceError  # noqa: E402
from app.modeling.contracts import CapabilityStatus  # noqa: E402


def promote_artifact(
    artifact_id: str,
    destination_root: Path,
    *,
    catalog: GovernanceCatalog,
    opener: Callable[..., BinaryIO] = urllib.request.urlopen,
) -> tuple[Path, Path]:
    record = catalog.artifact(artifact_id)
    if record.capability_status == CapabilityStatus.blocked:
        raise GovernanceError(f"artifact is blocked by governance policy: {artifact_id}")
    root = destination_root.resolve()
    root.mkdir(parents=True, exist_ok=True)
    destination = root / record.filename
    if destination.exists():
        catalog.verify_artifact(artifact_id, destination, record.capability_status)
        receipt = destination.with_suffix(destination.suffix + ".verified.json")
        _write_or_verify_receipt(receipt, record, catalog)
        return destination, receipt

    digest = hashlib.sha256()
    size = 0
    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(prefix=f".{record.filename}.", dir=root, delete=False) as target:
            temporary_path = Path(target.name)
            with opener(record.source_url, timeout=120) as source:
                while chunk := source.read(1024 * 1024):
                    target.write(chunk)
                    digest.update(chunk)
                    size += len(chunk)
            target.flush()
            os.fsync(target.fileno())
        if size != record.size_bytes:
            raise GovernanceError(f"downloaded artifact size mismatch: {size} != {record.size_bytes}")
        if digest.hexdigest() != record.sha256:
            raise GovernanceError("downloaded artifact SHA-256 mismatch")
        os.chmod(temporary_path, 0o440)
        os.replace(temporary_path, destination)
        temporary_path = None
    finally:
        if temporary_path and temporary_path.exists():
            temporary_path.unlink()

    receipt = destination.with_suffix(destination.suffix + ".verified.json")
    _write_or_verify_receipt(receipt, record, catalog)
    return destination, receipt


def _receipt_payload(record: ArtifactRecord, catalog: GovernanceCatalog) -> dict[str, object]:
    return {
        "artifact_id": record.artifact_id,
        "filename": record.filename,
        "sha256": record.sha256,
        "size_bytes": record.size_bytes,
        "source_revision": record.source_revision,
        "source_url": record.source_url,
        "policy_revision": catalog.policy_revision,
        "catalog_sha256": catalog.source_fingerprint(),
        "verified_at": datetime.now(UTC).isoformat(),
    }


def _write_or_verify_receipt(
    receipt: Path, record: ArtifactRecord, catalog: GovernanceCatalog
) -> None:
    expected = _receipt_payload(record, catalog)
    if receipt.exists():
        try:
            existing = json.loads(receipt.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise GovernanceError(f"artifact receipt is unreadable: {receipt}") from exc
        immutable_fields = set(expected) - {"verified_at"}
        mismatch = {
            name: {"actual": existing.get(name), "expected": expected[name]}
            for name in immutable_fields
            if existing.get(name) != expected[name]
        }
        if mismatch:
            raise GovernanceError(f"artifact receipt does not match governed artifact: {mismatch}")
        return
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", prefix=f".{receipt.name}.", dir=receipt.parent, delete=False
    ) as handle:
        receipt_temp = Path(handle.name)
        json.dump(expected, handle, indent=2, sort_keys=True)
        handle.write("\n")
        handle.flush()
        os.fsync(handle.fileno())
    try:
        try:
            os.link(receipt_temp, receipt)
        except FileExistsError:
            _write_or_verify_receipt(receipt, record, catalog)
    finally:
        receipt_temp.unlink(missing_ok=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Explicitly download and atomically promote an allowlisted model.")
    parser.add_argument("artifact_id")
    parser.add_argument("--destination-root", required=True, type=Path)
    parser.add_argument(
        "--accept-network-download",
        action="store_true",
        help="Required acknowledgement; application runtimes must never invoke this tool.",
    )
    args = parser.parse_args(argv)
    if not args.accept_network_download:
        parser.error("--accept-network-download is required")
    try:
        destination, receipt = promote_artifact(
            args.artifact_id,
            args.destination_root,
            catalog=GovernanceCatalog.default(),
        )
    except GovernanceError as exc:
        print(json.dumps({"status": "blocked", "reason": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    print(json.dumps({"status": "promoted", "path": str(destination), "receipt": str(receipt)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
