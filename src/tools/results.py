import json

from langchain_core.messages import ToolMessage

def extract_payload(message):
    artifact = message.artifact

    if isinstance(artifact, dict):
        structured_content = artifact.get("structured_content")

        if isinstance(structured_content, dict):
            return structured_content

    content = message.content

    if isinstance(content, str):
        return json.loads(content)

    if isinstance(content, list):
        for block in content:
            if isinstance(block, dict) and block.get("type") == "text":
                try:
                    payload = json.loads(block["text"])

                    if isinstance(payload, dict):
                        return payload

                except json.JSONDecodeError:
                    continue

    raise ValueError("No valid SQL result found.")

def get_latest_sql_rows(messages):
    for message in reversed(messages):

        if not isinstance(message, ToolMessage):
            continue

        if message.name != "execute_sql":
            continue

        if message.status == "error":
            raise ValueError("The latest SQL query failed.")

        payload = extract_payload(message)

        if payload.get("success") is not True:
            raise ValueError("The SQL query was not successful.")

        statements = payload.get("data", {}).get("statements", [])

        if len(statements) != 1:
            raise ValueError("Expected a single SQL result set.")

        statement = statements[0]

        if statement.get("truncated"):
            raise ValueError("The SQL result was truncated.")

        rows = statement.get("rows")

        if not isinstance(rows, list):
            raise ValueError("Invalid SQL result format.")

        if not rows:
            raise ValueError("The SQL query returned no rows.")

        return rows

    raise ValueError("No SQL query has been executed.")