import re


KEYWORDS_FOR_NEW_LINES = (
    "FROM",
    "JOIN",
    "LEFT JOIN",
    "RIGHT JOIN",
    "INNER JOIN",
    "OUTER JOIN",
    "WHERE",
    "GROUP BY",
    "ORDER BY",
    "HAVING",
    "LIMIT",
)


def format_sql(sql: str | None) -> str | None:
    if sql is None:
        return None

    formatted = " ".join(sql.strip().split())

    for keyword in sorted(KEYWORDS_FOR_NEW_LINES, key=len, reverse=True):
        formatted = re.sub(
            rf"\s+\b{keyword}\b",
            f"\n{keyword}",
            formatted,
            flags=re.IGNORECASE,
        )

    formatted = re.sub(r"\bSELECT\b", "SELECT", formatted, flags=re.IGNORECASE)
    formatted = re.sub(r"\bWITH\b", "WITH", formatted, flags=re.IGNORECASE)

    return formatted
