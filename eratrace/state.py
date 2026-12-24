"""Persistent atomic project state, SHA-256 scene caching, and crash recovery."""

from __future__ import annotations

import hashlib
import json
import os
import tempfile
import time
from typing import Any, Dict, List, Optional


VALID_MODES = ("PLAN_ONLY", "PREVIEW", "FULL_RENDER")
WORKFLOW_STAGES = [
    "channel_onboarding",
    "channel_research",
    "topic_selection",
    "production_settings",
    "visual_selection",
    "research_and_script",
    "storyboard",
    "preview_approval",
    "render",
    "quality_inspection",
    "final_delivery",
]


def canonical_hash(payload: Any) -> str:
    """Return a stable SHA-256 hex digest for JSON-serializable data."""
    blob = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:16]


def file_sha256(path: str, max_bytes: Optional[int] = None) -> str:
    h = hashlib.sha256()
    read = 0
    with open(path, "rb") as fh:
        while True:
            chunk = fh.read(65536)
            if not chunk:
                break
            if max_bytes is not None and read + len(chunk) > max_bytes:
                h.update(chunk[: max_bytes - read])
                break
            h.update(chunk)
            read += len(chunk)
    return h.hexdigest()[:16]


def atomic_write_json(path: str, data: Dict[str, Any]) -> None:
    """Atomically write JSON via same-directory temp file + os.replace()."""
    parent = os.path.dirname(os.path.abspath(path))
    os.makedirs(parent, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(prefix=".eratrace_", suffix=".tmp", dir=parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_path, path)
    except Exception:
        if os.path.exists(tmp_path):
            try:
                os.unlink(tmp_path)
            except OSError:
                pass
        raise


def load_json(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


class ProjectState:
    """Persistent checkpointed state allowing any agent/session to resume work."""

    def __init__(self, project_dir: str):
        self.project_dir = os.path.abspath(project_dir)
        self.path = os.path.join(self.project_dir, "project_state.json")
        self.cache_dir = os.path.join(self.project_dir, ".eratrace_cache", "scenes")
        self.data: Dict[str, Any] = self._default_state()
        if os.path.exists(self.path):
            loaded = load_json(self.path)
            if isinstance(loaded, dict):
                self.data.update(loaded)

    def _default_state(self) -> Dict[str, Any]:
        now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        return {
            "schema_version": "1.0.0",
            "product": "EraTrace",
            "creator": "Flixora",
            "created_at": now,
            "updated_at": now,
            "stage": "channel_onboarding",
            "mode": "PLAN_ONLY",
            "channel_profile": {},
            "selected_topic": None,
            "preset_id": None,
            "completed_scenes": {},
            "failed_scenes": {},
            "artifacts": {},
            "qa_summary": None,
            "history": [],
        }

    def save(self) -> None:
        self.data["updated_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        atomic_write_json(self.path, self.data)

    def set_stage(self, stage: str, note: str = "") -> None:
        if stage not in WORKFLOW_STAGES:
            raise ValueError(f"Unknown workflow stage: {stage}")
        self.data["stage"] = stage
        self.data.setdefault("history", []).append(
            {
                "stage": stage,
                "note": note,
                "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            }
        )
        self.save()

    def set_mode(self, mode: str) -> None:
        if mode not in VALID_MODES:
            raise ValueError(f"Invalid mode '{mode}'. Expected one of {VALID_MODES}.")
        self.data["mode"] = mode
        self.save()

    def scene_chunk_path(self, scene_id: str, scene_hash: str) -> str:
        safe_id = "".join(c if c.isalnum() or c in "-_" else "_" for c in scene_id)
        os.makedirs(self.cache_dir, exist_ok=True)
        return os.path.join(self.cache_dir, f"{safe_id}_{scene_hash}.mp4")

    def mark_scene_complete(self, scene_id: str, scene_hash: str, chunk_path: str, frames: int, duration_s: float) -> None:
        self.data.setdefault("completed_scenes", {})[scene_id] = {
            "hash": scene_hash,
            "path": os.path.abspath(chunk_path),
            "frames": frames,
            "duration_s": round(duration_s, 3),
            "completed_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        self.data.setdefault("failed_scenes", {}).pop(scene_id, None)
        self.save()

    def mark_scene_failed(self, scene_id: str, error: str, attempts: int) -> None:
        self.data.setdefault("failed_scenes", {})[scene_id] = {
            "error": str(error)[:500],
            "attempts": attempts,
            "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        self.save()

    def get_cached_chunk(self, scene_id: str, scene_hash: str) -> Optional[str]:
        entry = self.data.get("completed_scenes", {}).get(scene_id)
        if entry and entry.get("hash") == scene_hash:
            path = entry.get("path", "")
            if path and os.path.exists(path) and os.path.getsize(path) > 0:
                return path
        candidate = self.scene_chunk_path(scene_id, scene_hash)
        if os.path.exists(candidate) and os.path.getsize(candidate) > 0:
            return candidate
        return None

    def register_artifact(self, key: str, path: str) -> None:
        self.data.setdefault("artifacts", {})[key] = os.path.abspath(path)
        self.save()

    def summary(self) -> Dict[str, Any]:
        return {
            "project_dir": self.project_dir,
            "stage": self.data.get("stage"),
            "mode": self.data.get("mode"),
            "preset_id": self.data.get("preset_id"),
            "selected_topic": self.data.get("selected_topic"),
            "completed_scene_count": len(self.data.get("completed_scenes", {})),
            "failed_scene_count": len(self.data.get("failed_scenes", {})),
            "artifacts": list(self.data.get("artifacts", {}).keys()),
            "updated_at": self.data.get("updated_at"),
        }
