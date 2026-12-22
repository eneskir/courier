"""The project index: which projects exist, where their checkouts are, and which was touched last.

Recency is a cache of the journals and can be rebuilt; names and paths are the index's own data.
"""

import json
import os
import re
import unicodedata
from dataclasses import dataclass, replace
from datetime import datetime

from . import strict_json
from .records import RecordError, format_time, parse_time

INDEX_VERSION = 1
MAX_NAME_LENGTH = 64

_ID = re.compile(r"[0-9a-f]{12}")
_DEVICE_DIGITS = "123456789\u00b9\u00b2\u00b3"
_RESERVED = {"con", "prn", "aux", "nul"} | {f"{port}{n}" for port in ("com", "lpt") for n in _DEVICE_DIGITS}
_FORBIDDEN = set('<>:"/\\|?*')


class ProjectIndexError(ValueError):
    """An index file or project name that cannot be used."""


@dataclass(frozen=True)
class Project:
    id: str
    name: str
    paths: tuple
    last: datetime | None = None
    by: str = ""


INDEX_FILE = "index.json"


def check_name(name):
    """Return the project name if it is safe as a display name and a folder name, else raise."""
    if not isinstance(name, str):
        raise ProjectIndexError("project name is not text")
    name = unicodedata.normalize("NFC", name)
    if not name or name != name.strip() or len(name) > MAX_NAME_LENGTH:
        raise ProjectIndexError(f"project name must be 1 to {MAX_NAME_LENGTH} characters without outer spaces")
    if name.startswith(".") or name.endswith("."):
        raise ProjectIndexError("project name cannot start or end with a dot")
    if name.casefold() == INDEX_FILE:
        raise ProjectIndexError(f"{INDEX_FILE!r} is the brain's own file")
    if any(ch in _FORBIDDEN or unicodedata.category(ch).startswith("C") for ch in name):
        raise ProjectIndexError('project name cannot contain control characters or any of < > : " / \\ | ? *')
    if name.split(".")[0].strip().casefold() in _RESERVED:
        raise ProjectIndexError(f"project name {name!r} is reserved on Windows")
    return name


def parse_index(text):
    """Parse index.json strictly: an unreadable index is an error, never an empty index."""
    try:
        data = strict_json.loads(text)
    except strict_json.JsonError as error:
        raise ProjectIndexError(f"index: {error}") from None
    if not isinstance(data, dict) or set(data) != {"version", "projects"}:
        raise ProjectIndexError("index must have exactly 'version' and 'projects'")
    version = data["version"]
    if not isinstance(version, int) or isinstance(version, bool) or version < 1:
        raise ProjectIndexError("index version is not a positive integer")
    if version > INDEX_VERSION:
        raise ProjectIndexError(f"index was written by a newer version (index version {version})")
    raw_projects = data["projects"]
    if not isinstance(raw_projects, dict):
        raise ProjectIndexError("index 'projects' is not an object")
    projects = {}
    for project_id, raw in raw_projects.items():
        if not _ID.fullmatch(project_id):
            raise ProjectIndexError(f"bad project id {project_id!r}")
        if not isinstance(raw, dict) or not {"name", "paths"} <= set(raw) <= {"name", "paths", "last", "by"}:
            raise ProjectIndexError(f"project {project_id} has missing or unknown fields")
        paths = raw["paths"]
        if not isinstance(paths, list) or not all(isinstance(path, str) and path for path in paths):
            raise ProjectIndexError(f"project {project_id} paths must be a list of non-empty strings")
        if not all(chr(0) not in path and os.path.abspath(path) == path for path in paths):
            raise ProjectIndexError(f"project {project_id} has a checkout path that is not a full, normalized path")
        by = raw.get("by", "")
        if not isinstance(by, str):
            raise ProjectIndexError(f"project {project_id} 'by' is not text")
        try:
            last = parse_time(raw["last"]) if raw.get("last") is not None else None
        except RecordError as error:
            raise ProjectIndexError(f"project {project_id}: {error}") from None
        projects[project_id] = Project(project_id, check_name(raw["name"]), tuple(paths), last, by)
    names = [project.name.casefold() for project in projects.values()]
    if len(names) != len(set(names)):
        raise ProjectIndexError("two projects have the same name (case ignored)")
    paths = [os.path.normcase(path) for project in projects.values() for path in project.paths]
    if len(paths) != len(set(paths)):
        raise ProjectIndexError("a checkout path belongs to more than one project")
    return projects


def dump_index(projects):
    data = {"version": INDEX_VERSION, "projects": {}}
    for project_id in sorted(projects):
        project = projects[project_id]
        entry = {"name": project.name, "paths": list(project.paths)}
        if project.last is not None:
            entry["last"] = format_time(project.last)
            entry["by"] = project.by
        data["projects"][project_id] = entry
    return json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def find_by_name(projects, name):
    wanted = unicodedata.normalize("NFC", name).casefold()
    return next((p for p in projects.values() if p.name.casefold() == wanted), None)


def touch(projects, project_id, moment, by):
    """Record the latest write to a project; an older write arriving late changes nothing."""
    project = projects[project_id]
    if project.last is not None and project.last >= moment:
        return projects
    return {**projects, project_id: replace(project, last=moment, by=by)}
