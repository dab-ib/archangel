import os
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

console = Console(force_terminal=True) if os.getenv("ARCHANGEL_FORCE_COLOR") else Console()

def display_review(review_data):
    """
    Displays the review in a clean, developer-friendly way.
    Handles both a single JSON list or a wrapped list.
    """
    # If LLM wrapped it in a key, try to extract.
    if isinstance(review_data, dict):
        # Check for common keys like "issues", "review", etc.
        for key in ["issues", "review", "result", "items"]:
            if key in review_data and isinstance(review_data[key], list):
                review_data = review_data[key]
                break
        else:
            # If still a dict and no known list key, maybe it's a single issue?
            if "severity" in review_data:
                review_data = [review_data]
            else:
                # If it's a dict but doesn't have our structure, we might be in trouble.
                # Let's try to find any list in the dict values.
                for val in review_data.values():
                    if isinstance(val, list):
                        review_data = val
                        break

    if not isinstance(review_data, list):
        console.print("[yellow]Could not parse review into a list of issues.[/yellow]")
        console.print(str(review_data))
        return

    if not review_data:
        console.print("[green]No issues found. Great job![/green]")
        return

    console.print(Panel("[bold]ARCHANGEL REVIEW[/bold]", style="blue"))

    for issue in review_data:
        severity = issue.get("severity", "info").lower()
        color = "white"
        icon = "ℹ"

        if severity == "warning":
            color = "yellow"
            icon = "⚠"
        elif severity == "risk":
            color = "red"
            icon = "❌"

        header = Text(f"{icon} {severity.capitalize()}: {issue.get('title', 'No Title')}", style=f"bold {color}")

        details = f"[bold]File:[/bold] {issue.get('file', 'N/A')}\n"
        details += f"[bold]Line:[/bold] {issue.get('line', 'N/A')}\n"

        if issue.get("category") == "naming" and issue.get("symbol_name"):
            details += f"[bold]Method:[/bold] {issue.get('symbol_name')}\n"
            if issue.get("naming_score") is not None:
                details += f"[bold]Score:[/bold] {issue.get('naming_score')}/10\n"

        details += f"\n{issue.get('explanation', '')}\n\n"
        details += f"[bold green]Recommendation:[/bold green]\n{issue.get('suggested_improvement', '')}"

        console.print(Panel(details, title=header, border_style=color))
