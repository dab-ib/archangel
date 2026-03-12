import typer
from rich.console import Console
from rich.panel import Panel
from archangel.git_utils import get_staged_diff, get_staged_files
from archangel.architecture_context import load_architecture_rules
from archangel.prompt_builder import build_review_prompt, build_commit_msg_prompt
from archangel.ai_review import perform_review
from archangel.formatted_output import display_review
from archangel.naming_extractor import extract_methods_from_diff
from archangel.commit_message import display_commit_suggestion, format_commit_message, handle_commit_confirmation
from archangel.hooks import install_git_hook, remove_git_hook

app = typer.Typer(help="ARCHANGEL: AI-powered architectural review assistant.")
console = Console()

@app.command()
def review(
    mock: bool = typer.Option(False, help="Use mock review data for demonstration purposes."),
    staged: bool = typer.Option(True, "--staged", help="Perform review of staged changes.")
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
def commit_msg(
    mock: bool = typer.Option(False, help="Use mock commit message for demonstration purposes."),
    message: str = typer.Option(None, "--message", "-m", help="Existing commit message to improve.")
):
    """
    Generate an AI-powered commit message based on staged changes.
    """
    console.print("[bold blue]ARCHANGEL[/bold blue] is generating commit message...")

    # 1. Extract staged diff and files
    diff = get_staged_diff() if not mock else "dummy diff"
    staged_files = get_staged_files() if not mock else ["models.py", "controllers.py"]

    if not diff and not mock:
        console.print("[yellow]No staged changes found to generate a commit message.[/yellow]")
        return

    # 2. Load architecture context (optional)
    arch_rules = load_architecture_rules()

    if mock:
        console.print("[yellow]Using mock data...[/yellow]")
        commit_data = {
            "type": "feat",
            "scope": "invoice",
            "title": "add discount calculation to invoice totals",
            "body": [
                "introduce calculateDiscount() in InvoiceService",
                "update controller response structure",
                "adjust invoice total calculation"
            ]
        }
    else:
        # 3. Build prompt
        system_prompt, user_prompt = build_commit_msg_prompt(diff, staged_files, arch_rules, message)

        # 4. Perform AI generation
        with console.status("[bold blue]Generating with LLM...[/bold blue]"):
            try:
                commit_data = perform_review(system_prompt, user_prompt)
            except Exception as e:
                console.print(f"[red]Error during AI generation:[/red] {e}")
                return

    # 5. Formatted output
    display_commit_suggestion(commit_data)

    # 6. Handle confirmation and commit
    full_message = format_commit_message(commit_data)
    handle_commit_confirmation(full_message)

@app.command()
def install_hook():
    """
    Install a Git pre-commit hook that runs ARCHANGEL automatically.
    """
    console.print("Installing [bold blue]ARCHANGEL[/bold blue] Git hook...")
    
    success, message = install_git_hook()
    
    if success:
        console.print("✓ Git repository detected")
        console.print("✓ Hook created at .git/hooks/pre-commit")
        console.print("✓ Hook is executable")
        console.print("\n[green]ARCHANGEL will now run automatically before each commit.[/green]")
        console.print("\nTo remove the hook, run: [cyan]archangel remove-hook[/cyan]")
    else:
        console.print(f"[red]Error installing hook:[/red] {message}")

@app.command()
def remove_hook():
    """
    Remove the ARCHANGEL Git pre-commit hook.
    """
    console.print("Removing [bold blue]ARCHANGEL[/bold blue] Git hook...")
    
    success, message = remove_git_hook()
    
    if success:
        console.print(f"[green]{message}[/green]")
    else:
        console.print(f"[red]Error removing hook:[/red] {message}")

@app.command()
def info():
    """
    Display ARCHANGEL information and available features.
    """
    console.print(Panel(
        "[bold blue]ARCHANGEL[/bold blue] v0.1.0\n"
        "AI-powered Git commit review assistant.",
        title="[bold green]System Info[/bold green]",
        border_style="blue"
    ))

    features = [
        "🔍 [bold white]Architectural Review:[/bold white] Analyses staged changes for structural issues.",
        "🏷️ [bold white]Naming Score:[/bold white] Evaluates naming quality of methods and functions (0-10).",
        "🏗️ [bold white]Architecture Awareness:[/bold white] Uses .architecture.md rules for project context.",
        "📝 [bold white]Commit Message AI:[/bold white] Automatically generates or improves commit messages.",
        "🤖 [bold white]Multi-LLM Support:[/bold white] Support for OpenAI (GPT-4) and local models via Ollama.",
        "⚓ [bold white]Git Hook:[/bold white] Optional pre-commit hook for automated reviews."
    ]
    
    for feature in features:
        console.print(feature)
    
    console.print("\n[bold]Main Commands:[/bold]")
    console.print("  [cyan]archangel review[/cyan]       Perform AI review of staged changes.")
    console.print("  [cyan]archangel commit-msg[/cyan]   Generate a commit message suggestion.")
    console.print("  [cyan]archangel install-hook[/cyan] Install Git pre-commit hook.")
    console.print("  [cyan]archangel remove-hook[/cyan]  Remove Git pre-commit hook.")
    console.print("  [cyan]archangel --help[/cyan]       Show more detailed usage information.")

if __name__ == "__main__":
    app()
