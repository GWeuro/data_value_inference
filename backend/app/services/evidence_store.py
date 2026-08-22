from __future__ import annotations

import hashlib
import os
import tempfile
from dataclasses import dataclass
from pathlib import Path

from ..modeling.governance import GovernanceError


@dataclass(frozen=True)
class StoredEvidence:
    storage_uri: str
    sha256: str
    size_bytes: int


def resolve_governed_file(root: Path, key: str, expected_sha256: str) -> Path:
    if Path(key).is_absolute():
        raise GovernanceError("contract key must be relative to MODEL_CONTRACT_ROOT")
    base = root.resolve()
    candidate = (base / key).resolve()
    try:
        candidate.relative_to(base)
    except ValueError as exc:
        raise GovernanceError("contract key escapes MODEL_CONTRACT_ROOT") from exc
    if not candidate.is_file():
        raise GovernanceError(f"contract is missing: {key}")
    digest = hashlib.sha256(candidate.read_bytes()).hexdigest()
    if digest != expected_sha256.removeprefix("sha256:"):
        raise GovernanceError("contract SHA-256 mismatch")
    return candidate


def read_verified_evidence(
    root: Path, storage_uri: str, expected_sha256: str, *, max_size_bytes: int = 10_000_000
) -> bytes:
    base = root.resolve()
    if Path(storage_uri).is_absolute():
        raise GovernanceError("evidence storage URI must be relative")
    candidate = (base / storage_uri).resolve()
    try:
        candidate.relative_to(base)
    except ValueError as exc:
        raise GovernanceError("evidence storage URI escapes MODEL_EVIDENCE_ROOT") from exc
    if not candidate.is_file():
        raise GovernanceError(f"evidence artifact is missing: {storage_uri}")
    if candidate.stat().st_size > max_size_bytes:
        raise GovernanceError("evidence artifact exceeds the governed size limit")
    payload = candidate.read_bytes()
    if hashlib.sha256(payload).hexdigest() != expected_sha256.removeprefix("sha256:"):
        raise GovernanceError("evidence artifact SHA-256 mismatch")
    return payload


class EvidenceStore:
    def __init__(self, root: Path):
        self.root = root.resolve()

    def put(self, *, project_id: str, run_type: str, run_id: str, filename: str, payload: bytes) -> StoredEvidence:
        safe_parts = (project_id, run_type, run_id, filename)
        if any(part in {"", ".", ".."} or "/" in part or "\\" in part for part in safe_parts):
            raise GovernanceError("unsafe evidence storage component")
        directory = self.root / project_id / run_type / run_id
        directory.mkdir(parents=True, exist_ok=True)
        destination = directory / filename
        if destination.exists():
            existing = destination.read_bytes()
            if existing != payload:
                raise GovernanceError(f"immutable evidence artifact content conflict: {destination}")
            return StoredEvidence(
                storage_uri=str(destination.relative_to(self.root)),
                sha256=hashlib.sha256(existing).hexdigest(),
                size_bytes=len(existing),
            )
        with tempfile.NamedTemporaryFile(prefix=f".{filename}.", dir=directory, delete=False) as handle:
            temporary = Path(handle.name)
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        try:
            os.chmod(temporary, 0o440)
            try:
                os.link(temporary, destination)
            except FileExistsError:
                existing = destination.read_bytes()
                if existing != payload:
                    raise GovernanceError(
                        f"immutable evidence artifact content conflict: {destination}"
                    )
        finally:
            if temporary.exists():
                temporary.unlink()
        return StoredEvidence(
            storage_uri=str(destination.relative_to(self.root)),
            sha256=hashlib.sha256(payload).hexdigest(),
            size_bytes=len(payload),
        )
