import os

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_var, "1")

import faulthandler
import signal
import sys
import time

from app import app, start_background_jobs

application = app

_BASE_DIR = os.path.dirname(os.path.abspath(__file__))
_TMP_DIR = os.path.join(_BASE_DIR, "tmp")


def _dump_stacks(_signum, _frame):
    try:
        os.makedirs(_TMP_DIR, exist_ok=True)
        with open(os.path.join(_TMP_DIR, f"pila-{os.getpid()}.txt"), "w") as fh:
            faulthandler.dump_traceback(file=fh, all_threads=True)
    except OSError:
        faulthandler.dump_traceback(file=sys.stderr, all_threads=True)


if hasattr(signal, "SIGUSR1"):
    try:
        signal.signal(signal.SIGUSR1, _dump_stacks)
    except ValueError:
        pass


_SCHEDULERS_ENABLED = os.environ.get("TRANSALCA_SCHEDULERS", "1").strip().lower() not in {"0", "false", "no", "off"}
_scheduler_lock = None
_scheduler_started = False
_scheduler_next_try = 0.0


def _claim_scheduler_lock():
    global _scheduler_lock
    try:
        import fcntl
    except ImportError:
        return True
    os.makedirs(_TMP_DIR, exist_ok=True)
    handle = open(os.path.join(_TMP_DIR, "schedulers.lock"), "a")
    try:
        fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        handle.close()
        return False
    _scheduler_lock = handle
    return True


def _forget_scheduler_state_after_fork():
    global _scheduler_lock, _scheduler_started, _scheduler_next_try
    if _scheduler_lock is not None:
        _scheduler_lock.close()
    _scheduler_lock = None
    _scheduler_started = False
    _scheduler_next_try = 0.0


if hasattr(os, "register_at_fork"):
    os.register_at_fork(after_in_child=_forget_scheduler_state_after_fork)


def _start_schedulers_in_one_worker():
    global _scheduler_started, _scheduler_next_try
    if not _SCHEDULERS_ENABLED or _scheduler_started:
        return None
    now = time.monotonic()
    if now < _scheduler_next_try:
        return None
    _scheduler_next_try = now + 60
    if _claim_scheduler_lock():
        _scheduler_started = True
        start_background_jobs()
    return None


app.before_request_funcs.setdefault(None, []).insert(0, _start_schedulers_in_one_worker)
