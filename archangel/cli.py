import os
import typer
from rich.console import Console
from rich.panel import Panel
from archangel.git_utils import get_staged_diff, get_staged_files, get_hooks_dir, split_diff_into_review_units
from archangel.architecture_context import load_architecture_rules
from archangel.prompt_builder import build_review_prompt, build_commit_msg_prompt
from archangel.ai_review import perform_review
from archangel.formatted_output import display_review
from archangel.naming_extractor import extract_methods_from_diff
from archangel.commit_message import display_commit_suggestion, format_commit_message, handle_commit_confirmation
from archangel.hooks import install_git_hook, remove_git_hook
from archangel.review_processing import aggregate_review_findings

app = typer.Typer(help="ARCHANGEL: AI-powered architectural review assistant.")
console = Console(force_terminal=True) if os.getenv("ARCHANGEL_FORCE_COLOR") else Console()

@app.command()
def review(
    mock: bool = typer.Option(False, help="Use mock review data for demonstration purposes."),
    staged: bool = typer.Option(True, "--staged", help="Perform review of staged changes."),
    max_files: int = typer.Option(None, help="Limit review to the first N changed files."),
    max_hunks: int = typer.Option(None, help="Limit review to the first N diff hunks."),
    top_issues: int = typer.Option(10, help="Show at most N aggregated issues."),
    file_summary: bool = typer.Option(True, "--file-summary/--no-file-summary", help="Show a per-file risk summary.")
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
        review_data = {
            "issues": [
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
            ],
            "file_summaries": [
                {"file": "controllers.py", "issue_count": 2, "highest_severity": "risk"},
                {"file": "models.py", "issue_count": 1, "highest_severity": "warning"},
                {"file": "services.py", "issue_count": 1, "highest_severity": "risk"},
            ],
        }
    else:
        review_units = split_diff_into_review_units(diff, max_files=max_files, max_hunks=max_hunks)
        if not review_units:
            review_units = [{"file": "staged diff", "hunk_index": 1, "display_name": "staged diff#1", "diff": diff}]

        console.print(f"[green]Prepared {len(review_units)} review unit(s).[/green]")

        review_results = []
        for index, unit in enumerate(review_units, start=1):
            extracted_methods = extract_methods_from_diff(unit["diff"])
            if extracted_methods:
                console.print(
                    f"[green]Unit {index}/{len(review_units)}:[/green] "
                    f"{unit['display_name']} with {len(extracted_methods)} naming candidate(s)."
                )

            system_prompt, user_prompt = build_review_prompt(
                unit["diff"],
                arch_rules,
                extracted_methods,
                review_scope=f"review unit {index}/{len(review_units)} for {unit['display_name']}",
                max_issues=3,
            )

            try:
                if console.is_terminal:
                    with console.status(
                        f"[bold blue]Analyzing {unit['display_name']} ({index}/{len(review_units)})...[/bold blue]"
                    ):
                        response = perform_review(system_prompt, user_prompt)
                else:
                    console.print(
                        f"[bold blue]Analyzing {unit['display_name']} ({index}/{len(review_units)})...[/bold blue]"
                    )
                    response = perform_review(system_prompt, user_prompt)
            except Exception as e:
                console.print(f"[red]Error during AI review:[/red] {e}")
                return

            review_results.append({
                "unit": unit,
                "response": response,
            })

        review_data = aggregate_review_findings(review_results, top_n=top_issues)

    # 5. Formatted output
    display_review(review_data, show_file_summary=file_summary)

@app.command()
def commit_msg(
    mock: bool = typer.Option(False, help="Use mock commit message for demonstration purposes."),
    message: str = typer.Option(None, "--message", "-m", help="Existing commit message to improve."),
    update_file: str = typer.Option(None, "--update-file", help="Update this file with the suggestion instead of committing.")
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
        if console.is_terminal:
            with console.status("[bold blue]Generating with LLM...[/bold blue]"):
                try:
                    commit_data = perform_review(system_prompt, user_prompt)
                except Exception as e:
                    console.print(f"[red]Error during AI generation:[/red] {e}")
                    return
        else:
            console.print("[bold blue]Generating with LLM...[/bold blue]")
            try:
                commit_data = perform_review(system_prompt, user_prompt)
            except Exception as e:
                console.print(f"[red]Error during AI generation:[/red] {e}")
                return

    # 5. Formatted output
    display_commit_suggestion(commit_data)

    # 6. Handle confirmation and commit/update
    full_message = format_commit_message(commit_data)
    handle_commit_confirmation(full_message, update_file=update_file)

@app.command()
def validate_commit_msg(
    file: str = typer.Argument(..., help="Path to the commit message file.")
):
    """
    Validate a commit message file for Conventional Commits format.
    Used by the Git commit-msg hook.
    """
    try:
        import os
        if not os.path.exists(file):
            console.print(f"[red]Commit message file not found:[/red] {file}")
            raise typer.Exit(code=1)

        with open(file, "r") as f:
            content = f.read().strip()
        
        if not content:
            console.print("[red]Commit message is empty.[/red]")
            raise typer.Exit(code=1)

        # Simple validation for now
        import re
        pattern = r'^(feat|fix|refactor|docs|test|chore|perf|ci|style|build)(\([\w\-]+\))?: .+'
        first_line = content.split('\n')[0]
        
        if not bool(re.match(pattern, first_line)):
            console.print(f"[red]Invalid commit message format.[/red]")
            console.print(f"Message start: [yellow]{first_line}[/yellow]")
            console.print("\nExpected format: [bold]<type>(scope): <description>[/bold]")
            console.print("Types: feat, fix, refactor, docs, test, chore, perf, ci, style, build")
            console.print("Example: [green]feat(auth): add login functionality[/green]")
            raise typer.Exit(code=1)
        
        console.print("[green]✓ Commit message follows Conventional Commits.[/green]")
    except typer.Exit:
        raise
    except Exception as e:
        console.print(f"[red]Error validating commit message:[/red] {e}")
        raise typer.Exit(code=1)

@app.command()
def install_hook():
    """
    Install Git hooks (pre-commit and commit-msg) that run ARCHANGEL automatically.
    """
    console.print("Installing [bold blue]ARCHANGEL[/bold blue] Git hooks...")
    
    success, message = install_git_hook()
    
    if success:
        hooks_dir = get_hooks_dir()
        console.print(f"✓ Hooks directory detected: [cyan]{hooks_dir}[/cyan]")
        console.print("✓ pre-commit hook updated")
        console.print("✓ commit-msg hook updated")
        console.print("✓ hook files are executable")
        console.print("\nARCHANGEL will now:")
        console.print("- [bold]review code[/bold] before commit")
        console.print("- [bold]validate commit messages[/bold] during commit")
        console.print("\nTo remove the hooks, run: [cyan]archangel remove-hook[/cyan]")
    else:
        console.print(f"[red]Error installing hooks:[/red] {message}")

@app.command()
def remove_hook():
    """
    Remove the ARCHANGEL Git hooks.
    """
    console.print("Removing [bold blue]ARCHANGEL[/bold blue] Git hooks...")
    
    success, message = remove_git_hook()
    
    if success:
        console.print(f"✓ pre-commit ARCHANGEL section removed")
        console.print(f"✓ commit-msg ARCHANGEL section removed")
        console.print("\n[green]ARCHANGEL hook integration removed.[/green]")
    else:
        console.print(f"[red]Error removing hooks:[/red] {message}")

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
        "⚓ [bold white]Git Hooks:[/bold white] Automated review and commit message validation."
    ]
    
    for feature in features:
        console.print(feature)
    
    console.print("\n[bold]Main Commands:[/bold]")
    console.print("  [cyan]archangel review[/cyan]       Perform AI review of staged changes.")
    console.print("  [cyan]archangel commit-msg[/cyan]   Generate a commit message suggestion.")
    console.print("  [cyan]archangel validate-commit-msg[/cyan] Validate a commit message file.")
    console.print("  [cyan]archangel install-hook[/cyan] Install Git hooks (pre-commit, commit-msg).")
    console.print("  [cyan]archangel remove-hook[/cyan]  Remove Git hooks.")
    console.print("  [cyan]archangel --help[/cyan]       Show more detailed usage information.")

if __name__ == "__main__":
    app()
