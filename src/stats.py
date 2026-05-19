"""Statistics queries for skill-tracker."""

from src.db import query_aggregate


def get_stats(filters=None):
    """Overall statistics."""
    result = query_aggregate(
        """SELECT
            COUNT(*) as total_calls,
            MIN(timestamp) as first_call,
            MAX(timestamp) as last_call,
            COUNT(DISTINCT skill_name) as unique_skills,
            COUNT(DISTINCT project_path) as unique_projects
        FROM skill_calls {WHERE}""",
        filters=filters
    )
    stats = result[0] if result else {}

    by_type = query_aggregate(
        """SELECT skill_type, COUNT(*) as count
        FROM skill_calls {WHERE}
        GROUP BY skill_type ORDER BY count DESC""",
        filters=filters
    )
    stats["by_type"] = by_type
    return stats


def get_top(n=10, filters=None):
    """Top N most-used skills."""
    return query_aggregate(
        """SELECT
            skill_name,
            skill_type,
            COUNT(*) as count,
            ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM skill_calls {WHERE}), 1) as pct
        FROM skill_calls {WHERE}
        GROUP BY skill_name
        ORDER BY count DESC
        LIMIT ?""",
        params=[n],
        filters=filters
    )


def get_recent(n=10, filters=None):
    """Most recent N calls."""
    return query_aggregate(
        """SELECT
            timestamp, skill_name, skill_type,
            project_name, success
        FROM skill_calls {WHERE}
        ORDER BY timestamp DESC LIMIT ?""",
        params=[n],
        filters=filters
    )


def get_daily(filters=None):
    """Daily aggregation (last 30 days)."""
    return query_aggregate(
        """SELECT
            DATE(timestamp) as date,
            COUNT(*) as count
        FROM skill_calls {WHERE}
        GROUP BY DATE(timestamp)
        ORDER BY date DESC LIMIT 30""",
        filters=filters
    )


def get_weekly(filters=None):
    """Weekly aggregation."""
    return query_aggregate(
        """SELECT
            STRFTIME('%Y-W%W', timestamp) as week,
            COUNT(*) as count
        FROM skill_calls {WHERE}
        GROUP BY STRFTIME('%Y-W%W', timestamp)
        ORDER BY week DESC LIMIT 12""",
        filters=filters
    )


def get_by_project(filters=None):
    """Usage by project."""
    return query_aggregate(
        """SELECT
            project_name,
            project_path,
            COUNT(*) as count,
            ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM skill_calls {WHERE}), 1) as pct,
            GROUP_CONCAT(DISTINCT skill_name) as skills
        FROM skill_calls {WHERE}
        GROUP BY project_path
        ORDER BY count DESC""",
        filters=filters
    )


def get_by_type(filters=None):
    """Usage by skill source type."""
    return query_aggregate(
        """SELECT
            skill_type,
            COUNT(*) as count,
            ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM skill_calls {WHERE}), 1) as pct
        FROM skill_calls {WHERE}
        GROUP BY skill_type
        ORDER BY count DESC""",
        filters=filters
    )
