"""In-memory chat sessions until PostgreSQL is added in Week 4."""

from typing import Optional

_sessions: dict[str, list[dict[str, str]]] = {}


def get_history(session_id: str) -> list[dict[str, str]]:
    return list(_sessions.get(session_id, []))


def append_message(session_id: str, role: str, content: str) -> None:
    if session_id not in _sessions:
        _sessions[session_id] = []
    _sessions[session_id].append({"role": role, "content": content})
