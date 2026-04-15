"""jupyter-server-proxy configuration for Arize Phoenix.

This module registers Phoenix as a managed process that JupyterLab starts
and proxies automatically. The entry point is declared in pyproject.toml:

    [project.entry-points."jupyter_serverproxy_servers"]
    phoenix = "sagemaker_phoenix:setup_phoenix"

Once installed, Phoenix is available at:
    - JupyterLab: /proxy/6006/
    - SageMaker Studio: /jupyter/default/proxy/6006/
    - SageMaker Code Editor: /codeeditor/default/proxy/6006/

jupyter-server-proxy handles all base-path rewriting, so Phoenix's React
Router and static assets resolve correctly without custom HTML munging.
"""

import os
import shutil


def setup_phoenix():
    """Return jupyter-server-proxy configuration for Phoenix."""

    # Phoenix stores trace data in a local SQLite DB by default.
    # Put it in a well-known location so it survives kernel restarts.
    storage_dir = os.environ.get(
        "PHOENIX_STORAGE_DIR",
        os.path.expanduser("~/.phoenix"),
    )
    os.makedirs(storage_dir, exist_ok=True)

    # Find the phoenix executable
    phoenix_bin = shutil.which("phoenix")
    if phoenix_bin:
        command = [phoenix_bin, "serve"]
    else:
        # Fallback to python module invocation
        command = ["python", "-m", "phoenix.server.main", "serve"]

    return {
        "command": command,
        "port": int(os.environ.get("PHOENIX_PORT", "6006")),
        "timeout": 30,
        "absolute_url": False,
        "launcher_entry": {
            "title": "Phoenix Traces",
            "icon_path": _get_icon_path(),
        },
        "environment": {
            "PHOENIX_PORT": os.environ.get("PHOENIX_PORT", "6006"),
            "PHOENIX_STORAGE_DIR": storage_dir,
        },
    }


def _get_icon_path():
    """Return path to the Phoenix launcher icon, or None if not bundled."""
    icon = os.path.join(os.path.dirname(__file__), "icon.svg")
    return icon if os.path.exists(icon) else None
