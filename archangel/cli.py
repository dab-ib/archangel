import typer
from rich.console import Console
from archangel.git_utils import get_staged_diff
from archangel.architecture_context import load_architecture_rules
from archangel.prompt_builder import build_review_prompt
from archangel.ai_review import perform_review
from archangel.formatted_output import display_review

app = typer.Typer()
console = Console()

@app.command()
def review():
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

if __name__ == "__main__":
    app()
