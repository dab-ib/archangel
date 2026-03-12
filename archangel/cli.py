import typer
from rich.console import Console
from archangel.git_utils import get_staged_diff
from archangel.architecture_context import load_architecture_rules
from archangel.prompt_builder import build_review_prompt
from archangel.ai_review import perform_review
from archangel.formatted_output import display_review

app = typer.Typer(help="ARCHANGEL: AI-powered architectural review assistant.")
console = Console()

@app.command()
def review(
    mock: bool = typer.Option(False, help="Use mock review data for demonstration purposes.")
):
    """
    Perform an AI-powered architectural review of the staged changes.
    """
    console.print("[bold blue]ARCHANGEL[/bold blue] is starting review...")
    
    # 1. Extract staged diff
    diff = get_staged_diff()
    if not diff:
        console.print("[yellow]No staged changes found to review.[/yellow]")
        return

    # 2. Load architecture context
    arch_rules = load_architecture_rules()
    if arch_rules:
        console.print("[green]Found architecture rules.[/green]")
    else:
        console.print("[dim]No .architecture.md found, using default criteria.[/dim]")

    if mock:
        console.print("[yellow]Using mock data...[/yellow]")
        review_data = [
            {
                "severity": "warning",
                "title": "Business logic in controller",
                "file": "OrderController.py",
                "line": 3,
                "explanation": "Calculation of discount found in process_order method. Controllers should only handle requests and responses.",
                "suggested_improvement": "Move discount calculation to a Service class."
            },
            {
                "severity": "info",
                "title": "Complexity in process_order",
                "file": "OrderController.py",
                "line": 10,
                "explanation": "Multiple if-elif statements for user types. This might become hard to maintain.",
                "suggested_improvement": "Consider using a Strategy pattern or a mapping for user types."
            }
        ]
    else:
        # 3. Build prompt
        system_prompt, user_prompt = build_review_prompt(diff, arch_rules)

        # 4. Perform AI review
        with console.status("[bold blue]Analyzing with LLM...[/bold blue]"):
            try:
                review_data = perform_review(system_prompt, user_prompt)
            except Exception as e:
                console.print(f"[red]Error during AI review:[/red] {e}")
                return

    # 5. Formatted output
    display_review(review_data)

@app.command()
def info():
    """
    Display ARCHANGEL information.
    """
    console.print("[bold blue]ARCHANGEL[/bold blue] v0.1.0")
    console.print("AI-powered architectural review for your git diffs.")

if __name__ == "__main__":
    app()
