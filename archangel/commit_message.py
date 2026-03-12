from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from archangel.git_utils import commit_changes

console = Console()

def format_commit_message(commit_data: dict) -> str:
    """
    Formats the structured commit message into a standard string.
    """
    commit_type = commit_data.get("type", "feat")
    scope = commit_data.get("scope")
    title = commit_data.get("title", "")
    body = commit_data.get("body", [])

    header = f"{commit_type}"
    if scope:
        header += f"({scope})"
    header += f": {title}"

    full_message = header
    if body:
        full_message += "\n\n"
        full_message += "\n".join([f"* {item}" for item in body])

    return full_message

def display_commit_suggestion(commit_data: dict):
    """
    Displays the commit message suggestion in a rich panel.
    """
    commit_type = commit_data.get("type", "feat")
    scope = commit_data.get("scope")
    title = commit_data.get("title", "")
    body = commit_data.get("body", [])

    header_text = Text(f"{commit_type}", style="bold cyan")
    if scope:
        header_text.append(f"({scope})", style="bold magenta")
    header_text.append(f": {title}", style="bold white")

    content = Text("")
    if body:
        for item in body:
            content.append(f"* {item}\n", style="white")

    console.print(Panel(content, title=header_text, subtitle="ARCHANGEL Commit Message Suggestion", border_style="blue"))

def handle_commit_confirmation(commit_message: str) -> bool:
    """
    Asks the user for confirmation and performs the commit.
    """
    confirm = console.input("[bold yellow]Accept suggestion? (Y/n): [/bold yellow]").strip().lower()
    
    if confirm in ["", "y", "yes"]:
        if commit_changes(commit_message):
            console.print("[green]Successfully committed changes.[/green]")
            return True
        else:
            console.print("[red]Failed to commit changes.[/red]")
            return False
    else:
        console.print("[yellow]Commit aborted by user.[/yellow]")
        return False
