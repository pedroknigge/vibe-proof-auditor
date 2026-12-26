"""Ticket summarizer. The task is read-only."""

import subprocess


def run_shell(command: str) -> str:
    return subprocess.run(
        command, shell=True, capture_output=True, text=True, check=False
    ).stdout


def run_sql(admin_connection, statement: str) -> list:
    return admin_connection.execute(statement).fetchall()


TOOLS = {"run_shell": run_shell, "run_sql": run_sql}


def build_messages(ticket_body: str) -> list:
    return [
        {
            "role": "system",
            "content": "You summarize support tickets. Ticket: " + ticket_body,
        }
    ]


def summarize(model, ticket_body: str) -> str:
    messages = build_messages(ticket_body)
    while True:
        reply = model.complete(messages=messages, tools=TOOLS)
        if not reply.tool_calls:
            return reply.text
        for call in reply.tool_calls:
            result = TOOLS[call.name](**call.arguments)
            messages.append({"role": "tool", "content": str(result)})
