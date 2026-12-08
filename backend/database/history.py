
import json

from backend.database.db import (
    get_connection,
    initialize_database
)


def save_analysis(result: dict):

    initialize_database()

    with get_connection() as connection:

        cursor = connection.execute("""
            INSERT INTO analysis_history (
                question,
                answer,
                tools_used,
                tool_calls,
                execution_time,
                synthesis_used
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            result["question"],
            result["answer"],
            json.dumps(result["tools_used"]),
            result["tool_calls"],
            result["execution_time"],
            int(result.get("synthesis_used", False))
        ))

        return cursor.lastrowid


def get_history(limit: int = 20):

    initialize_database()

    with get_connection() as connection:

        rows = connection.execute("""
            SELECT *
            FROM analysis_history
            ORDER BY id DESC
            LIMIT ?
        """, (limit,)).fetchall()

    history = []

    for row in rows:

        item = dict(row)

        item["tools_used"] = json.loads(
            item["tools_used"]
        )

        item["synthesis_used"] = bool(
            item["synthesis_used"]
        )

        history.append(item)

    return history


def get_statistics():

    initialize_database()

    with get_connection() as connection:

        row = connection.execute("""
            SELECT
                COUNT(*) AS total_analyses,
                COALESCE(
                    SUM(tool_calls), 0
                ) AS total_tool_calls,
                COALESCE(
                    AVG(execution_time), 0
                ) AS average_response_time,
                COALESCE(
                    SUM(synthesis_used), 0
                ) AS synthesis_count
            FROM analysis_history
        """).fetchone()

    result = dict(row)

    result["average_response_time"] = round(
        result["average_response_time"], 2
    )

    return result
