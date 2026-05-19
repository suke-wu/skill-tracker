"""PostToolUse hook collector for skill-tracker.

Called by Claude Code via: skill-tracker collect
Reads JSON from stdin, extracts skill call info, writes to SQLite.
"""

import json
import os
import sys
from pathlib import Path

from src.db import insert_call


def classify_skill_type(skill_name, cwd):
    """Determine if skill is from plugin, global, or project."""
    if ":" in skill_name:
        return "plugin"
    skill_dir = skill_name.split(":")[0] if ":" in skill_name else skill_name
    global_path = Path.home() / ".claude" / "skills" / skill_dir
    if global_path.exists():
        return "global"
    project_path = Path(cwd) / ".claude" / "skills" / skill_dir
    if project_path.exists():
        return "project"
    return "unknown"


def extract_project_info(cwd):
    """Extract project path and name from cwd."""
    project_path = cwd or os.getcwd()
    project_name = os.path.basename(project_path)
    return project_path, project_name


def determine_success(tool_result):
    """Determine if skill execution was successful."""
    if not tool_result:
        return 1, ""
    if isinstance(tool_result, str):
        lower = tool_result.lower()
        if "error" in lower and "not found" in lower:
            return 0, tool_result[:200]
    return 1, ""


def run_collector():
    """Main entry point for the collect command."""
    try:
        raw = sys.stdin.read()
        if not raw.strip():
            return
        data = json.loads(raw)
    except (json.JSONDecodeError, Exception):
        return

    try:
        tool_input = data.get("tool_input", {})
        if isinstance(tool_input, str):
            try:
                tool_input = json.loads(tool_input)
            except (json.JSONDecodeError, Exception):
                tool_input = {}

        skill_name = tool_input.get("skill", "")
        if not skill_name:
            return

        args_str = tool_input.get("args", "")
        tool_result = data.get("tool_result", "")

        cwd = os.getcwd()
        project_path, project_name = extract_project_info(cwd)
        skill_type = classify_skill_type(skill_name, cwd)
        model = os.environ.get("ANTHROPIC_MODEL", "")
        session_id = data.get("session_id", "")
        tool_input_str = json.dumps(tool_input, ensure_ascii=False) if tool_input else ""
        success, error_message = determine_success(tool_result)

        insert_call(
            skill_name=skill_name,
            skill_type=skill_type,
            project_path=project_path,
            project_name=project_name,
            model=model,
            session_id=str(session_id),
            tool_input=tool_input_str,
            success=success,
            error_message=error_message,
        )
    except Exception:
        pass

    sys.exit(0)


if __name__ == "__main__":
    run_collector()
