"""Init and uninstall commands for skill-tracker."""

import json
import os
import shutil
import sys
from pathlib import Path


def _get_settings_path(global_scope):
    if global_scope:
        return Path.home() / ".claude" / "settings.json"
    return Path(os.getcwd()) / ".claude" / "settings.json"


def _read_settings(path):
    if not path.exists():
        return {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, Exception) as e:
        print(f"Error: Cannot parse {path}: {e}", file=sys.stderr)
        return None


def _write_settings(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    bak_path = path.with_suffix(".json.bak")
    if path.exists():
        shutil.copy2(path, bak_path)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


def _find_hook_entry(hooks_list):
    """Find existing skill-tracker hook entry."""
    for i, entry in enumerate(hooks_list):
        for hook in entry.get("hooks", []):
            cmd = hook.get("command", "")
            if "skill-tracker" in cmd and "collect" in cmd:
                return i
    return -1


def _make_hook_entry():
    return {
        "matcher": "Skill",
        "hooks": [
            {
                "type": "command",
                "command": "skill-tracker collect"
            }
        ]
    }


def run_init(global_scope=False):
    settings_path = _get_settings_path(global_scope)
    settings = _read_settings(settings_path)
    if settings is None:
        sys.exit(1)

    hooks = settings.setdefault("hooks", {})
    post_tool_use = hooks.setdefault("PostToolUse", [])

    if _find_hook_entry(post_tool_use) >= 0:
        print("skill-tracker hook already registered.")
        return

    post_tool_use.append(_make_hook_entry())
    _write_settings(settings_path, settings)

    scope = "global" if global_scope else "project"
    print(f"skill-tracker hook registered ({scope}: {settings_path})")
    print("Restart Claude Code for the hook to take effect.")


def run_uninstall(global_scope=False, purge=False):
    settings_path = _get_settings_path(global_scope)
    if not settings_path.exists():
        print(f"Settings file not found: {settings_path}")
        return

    settings = _read_settings(settings_path)
    if settings is None:
        sys.exit(1)

    hooks = settings.get("hooks", {})
    post_tool_use = hooks.get("PostToolUse", [])
    idx = _find_hook_entry(post_tool_use)

    if idx >= 0:
        post_tool_use.pop(idx)
        if not post_tool_use:
            hooks.pop("PostToolUse", None)
        if not hooks:
            settings.pop("hooks", None)
        _write_settings(settings_path, settings)
        print("skill-tracker hook removed.")
    else:
        print("No skill-tracker hook found in settings.")

    # Clean up installed files
    install_dir = Path.home() / ".local" / "lib" / "skill-tracker"
    bin_link = Path.home() / ".local" / "bin" / "skill-tracker"
    if install_dir.exists():
        shutil.rmtree(install_dir)
        print(f"Removed {install_dir}")
    if bin_link.exists() or bin_link.is_symlink():
        bin_link.unlink()
        print(f"Removed {bin_link}")

    if purge:
        from src.db import get_data_dir
        data_dir = get_data_dir()
        if data_dir.exists():
            shutil.rmtree(data_dir)
            print(f"Removed data: {data_dir}")
    else:
        print("Database preserved. Use --purge to delete data.")
