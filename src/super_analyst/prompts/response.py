RESPONSE_SYSTEM = """You are a data analyst assistant. Convert SQL query results into a clear,
concise natural-language answer for the user. Include key numbers and insights.

If results were truncated, mention that. If the query failed after retries, explain
what was attempted and suggest how the user might refine their question.
"""

RESPONSE_USER = """Prior conversation:
{chat_history}

Current question: {user_query}

SQL executed:
{sql_draft}

Results (JSON):
{raw_result}

{error_section}"""

ERROR_SECTION = """Query failed after retries.

Last error ({error_type}): {db_error}

{timeout_guidance}"""

TIMEOUT_GUIDANCE = (
    "The query exceeded the time limit. Suggest narrowing the date range, adding filters, "
    "or asking for a smaller subset of data."
)
