"""Refuse to run destructive demo tools against anything but a local stack."""

from __future__ import annotations

import os
import sys
from urllib.parse import urlparse

LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1", "host.docker.internal"}


def is_local(url: str) -> bool:
    host = (urlparse(url).hostname or "").lower()
    return host in LOCAL_HOSTS or host.endswith(".localhost") or host.startswith("127.")


def require_local(base_url: str, what: str) -> None:
    """Exit unless base_url and the Docker daemon are local.

    RUNLEDGER_DEMO_ALLOW_REMOTE=1 does NOT lift this for destructive tools: a reset of
    someone else's RunLedger is never a demo step.
    """
    if not is_local(base_url):
        sys.exit(f"refusing to {what}: {base_url} is not a local RunLedger")
    docker_host = os.environ.get("DOCKER_HOST", "")
    if docker_host and not docker_host.startswith(("unix://", "npipe://")):
        sys.exit(f"refusing to {what}: DOCKER_HOST={docker_host} points at a remote daemon")
    if os.environ.get("DOCKER_CONTEXT", "default") not in ("default", "desktop-linux"):
        sys.exit(f"refusing to {what}: DOCKER_CONTEXT is not the local default")
