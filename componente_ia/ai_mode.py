from __future__ import annotations

import os
import sys

import threading

MAX_MESSAGE_LENGTH = int(os.getenv("ASSISTANT_MAX_MESSAGE_LENGTH", "1000"))

_v11_assistant = None
_v11_lock = threading.Lock()

def is_v11_mode() -> bool:
    return os.getenv("TRANSALCA_AI_MODE", "").strip().lower() == "v11"

def is_lite_mode() -> bool:
    mode = os.getenv("TRANSALCA_AI_MODE", "").strip().lower()
    if mode in ("full", "v11"):
        return False
    if mode == "lite":
        return True
    if "componente_ia.assistant_orchestrator" in sys.modules:
        return False
    try:
        import componente_ia.assistant_orchestrator
        return False
    except ImportError:
        return True

def get_default_orchestrator():
    if is_v11_mode():
        global _v11_assistant
        with _v11_lock:
            if _v11_assistant is None:
                from componente_ia.v11_slm_lowram.assistant import HybridAssistantV11
                _v11_assistant = HybridAssistantV11.from_env()
            return _v11_assistant
    if is_lite_mode():
        from componente_ia.lite.lite_assistant import get_default_assistant

        return get_default_assistant()
    try:
        from componente_ia.assistant_orchestrator import get_default_orchestrator as full
        return full()
    except Exception:
        from componente_ia.lite.lite_assistant import get_default_assistant
        return get_default_assistant()

def build_response(message, session_id=None, history=None, **kwargs):
    if is_v11_mode():
        return get_default_orchestrator().respond(
            message, session_id=session_id, history=history, **kwargs,
        )
    if is_lite_mode():
        return get_default_orchestrator().respond(
            message, session_id=session_id, history=history, **kwargs,
        )
    try:
        from componente_ia.assistant_orchestrator import build_response as full
        return full(message, session_id=session_id, history=history, **kwargs)
    except Exception:
        return get_default_orchestrator().respond(
            message, session_id=session_id, history=history, **kwargs,
        )
