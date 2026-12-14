from contextvars import ContextVar
from typing import Callable, Optional

from pydantic import AliasChoices, BaseModel, Field
from rich.console import Console

from osa_tool.osa_agent.state import OSAState

console = Console()
_web_question_handler: ContextVar[Callable[["OSAState"], dict] | None] = ContextVar(
    "web_question_handler", default=None
)


class InitialChatInput(BaseModel):
    repository: str = Field(validation_alias=AliasChoices("repository", "repo_url"))
    user_request: str
    attachment: Optional[str] = None


def collect_user_input() -> InitialChatInput:
    """
    Collect required interactive input from the user via console.
    repository and user_request are required. The attachment is optional.
    """
    console.print("\n[bold green]Enter the parameters for analysis:[/]\n")

    repository = ""
    while not repository:
        repository = console.input("[cyan]Git URL, local repository path, or ZIP path:[/] ").strip()
        if not repository:
            console.print("[red]A repository is required![/]")

    user_request = ""
    while not user_request:
        user_request = console.input("[cyan]User request:[/] ").strip()
        if not user_request:
            console.print("[red]User request is required![/]")

    attachment = console.input(
        "[cyan]Attachment (optional, single value):[/] "
    ).strip()  # todo add attachment path validation

    # Convert empty string → None
    if not attachment:
        attachment = None

    return InitialChatInput(
        repository=repository,
        user_request=user_request,
        attachment=attachment,
    )


def wait_for_user_clarification(state: OSAState) -> dict:
    """
    Universal mechanism for requesting clarification.
    Supports multiple fields defined by the agent.
    """

    if not state.clarification_required:
        raise RuntimeError("wait_for_user_clarification called but no clarification was requested")

    web_handler = _web_question_handler.get()
    if web_handler is not None:
        return web_handler(state)

    payload = state.clarification_payload or {}
    question = payload.get("question", "Additional information required:")
    fields = payload.get("fields", [])

    console.print(f"\n[bold yellow]{question}[/]\n")

    answers = {}

    for field in fields:
        name = field["name"]
        prompt = field["prompt"]
        required = field.get("required", False)

        while True:
            value = console.input(f"[cyan]{prompt}[/] ").strip()
            if value or not required:
                break
            console.print("[red]This field is required![/]")

        answers[name] = value if value else None

    return answers
