import typer
from rich.console import Console
from archangel.git_utils import get_staged_diff
from archangel.architecture_context import load_architecture_rules
from archangel.prompt_builder import build_review_prompt
from archangel.ai_review import perform_review
from archangel.formatted_output import display_review
from archangel.naming_extractor import extract_methods_from_diff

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
    diff = get_staged_diff() if not mock else ""
    if not diff and not mock:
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
                "category": "architecture",
                "severity": "warning",
                "title": "Business logic in controller",
                "file": "controllers.py",
                "line": 4,
                "explanation": "Validation and discount calculation logic found in add_product method. Controllers should only handle requests and responses.",
                "suggested_improvement": "Move discount calculation to a Service class."
            },
            {
                "category": "naming",
                "severity": "risk",
                "title": "Meaningless method name",
                "file": "services.py",
                "line": 23,
                "symbol_name": "do_stuff",
                "naming_score": 2,
                "explanation": "The method name 'do_stuff' is too generic and doesn't reveal that it formats a date string.",
                "suggested_improvement": "rename to format_date_to_long_string"
            },
            {
                "category": "naming",
                "severity": "risk",
                "title": "Misleading method intent",
                "file": "controllers.py",
                "line": 26,
                "symbol_name": "get_user_status",
                "naming_score": 1,
                "explanation": "The method 'get_user_status' suggests a read-only operation, but the implementation actually performs a sensitive update (password reset token).",
                "suggested_improvement": "rename to reset_user_password_token or move the update logic to a service."
            },
            {
                "category": "naming",
                "severity": "warning",
                "title": "Vague method name",
                "file": "models.py",
                "line": 16,
                "symbol_name": "calculate",
                "naming_score": 5,
                "explanation": "The name 'calculate' is too vague for a method that performs specific arithmetic based on conditions.",
                "suggested_improvement": "rename to calculate_offset_or_sum"
            }
        ]
    else:
        # 3. Extract candidate methods for naming review
        extracted_methods = extract_methods_from_diff(diff)
        if extracted_methods:
            console.print(f"[green]Extracted {len(extracted_methods)} methods for naming review.[/green]")

        # 4. Build prompt
        system_prompt, user_prompt = build_review_prompt(diff, arch_rules, extracted_methods)

        # 5. Perform AI review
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
