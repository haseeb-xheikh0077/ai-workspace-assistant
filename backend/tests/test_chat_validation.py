import uuid

import pytest
from pydantic import ValidationError

from app.models.chat import ChatRequest


def test_message_strips_whitespace():
    req = ChatRequest(message="  hello world  ")
    assert req.message == "hello world"


def test_message_rejects_whitespace_only():
    with pytest.raises(ValidationError) as exc:
        ChatRequest(message="   \n\t  ")
    assert "whitespace" in str(exc.value).lower()


def test_message_rejects_empty_string():
    with pytest.raises(ValidationError):
        ChatRequest(message="")


def test_message_rejects_over_max_length():
    with pytest.raises(ValidationError):
        ChatRequest(message="x" * 10001)


def test_session_id_accepts_valid_uuid():
    sid = str(uuid.uuid4())
    req = ChatRequest(message="hi", session_id=sid)
    assert req.session_id == sid


def test_session_id_rejects_invalid_uuid():
    with pytest.raises(ValidationError) as exc:
        ChatRequest(message="hi", session_id="not-a-uuid")
    assert "uuid" in str(exc.value).lower()


def test_session_id_blank_becomes_none():
    req = ChatRequest(message="hi", session_id="   ")
    assert req.session_id is None
