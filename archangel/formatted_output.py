import os

from rich.console import Console
from rich.panel import Panel
from rich.text import Text

from archangel.review_processing import coerce_review_items

console = Console(force_terminal=True) if os.getenv("ARCHANGEL_FORCE_COLOR") else Console()


def display_review(review_data, show_file_summary: bool = True):
    """
    Displays the review in a clean, developer-friendly way.
    Handles both a single JSON list or a wrapped list.
    """
    file_summaries = []
    if isinstance(review_data, dict):
        file_summaries = review_data.get("file_summaries", [])

    review_data = coerce_review_items(review_data)

    if not isinstance(review_data, list):
        console.print("[yellow]Could not parse review into a list of issues.[/yellow]")
        console.print(str(review_data))
        return

    if not review_data:
        console.print("[green]No issues found. Great job![/green]")
        return

    console.print(Panel("[bold]ARCHANGEL REVIEW[/bold]", style="blue"))

    if show_file_summary and file_summaries:
        summary_lines = []
        for summary in file_summaries:
            summary_lines.append(
                f"[bold]{summary.get('file', 'unknown')}[/bold] - "
                f"{summary.get('issue_count', 0)} issues, highest severity: "
                f"{summary.get('highest_severity', 'info')}"
            )
        console.print(Panel("\n".join(summary_lines), title="Top Risks by File", border_style="cyan"))

    for issue in review_data:
        severity = issue.get("severity", "info").lower()
        color = "white"
        icon = "[i]"

        if severity == "warning":
            color = "yellow"
            icon = "[!]"
        elif severity == "risk":
            color = "red"
            icon = "[x]"

        header = Text(
            f"{icon} {severity.capitalize()}: {issue.get('title', 'No Title')}",
            style=f"bold {color}",
        )

        details = f"[bold]File:[/bold] {issue.get('file', 'N/A')}\n"
        details += f"[bold]Line:[/bold] {issue.get('line', 'N/A')}\n"

        if issue.get("category") == "naming" and issue.get("symbol_name"):
            details += f"[bold]Method:[/bold] {issue.get('symbol_name')}\n"
            if issue.get("naming_score") is not None:
                details += f"[bold]Score:[/bold] {issue.get('naming_score')}/10\n"

        details += f"\n{issue.get('explanation', '')}\n\n"
        details += f"[bold green]Recommendation:[/bold green]\n{issue.get('suggested_improvement', '')}"

        console.print(Panel(details, title=header, border_style=color))
