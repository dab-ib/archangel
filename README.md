# ARCHANGEL 👼

**AI-powered Git commit review assistant.**

ARCHANGEL is a developer tool that analyzes staged code changes (Git diffs) and provides architectural and semantic feedback that traditional static analysis tools often miss.

## !! DISCLAIMER !!
Currently this project is completly vibe coded for the https://www.devland.eu/ conference 2026 (AI-Vibecoding Challenge). Use it with caution! We will take care of it during the next couple of weeks.

## Key Features

- 🔍 **Architectural Review**: Analyzes staged changes for structural issues, complexity, and architectural violations.
- 🏷️ **Naming Score**: Evaluates naming quality of methods and functions on a scale of 0-10.
- 🏗️ **Architecture Awareness**: Integrates rules from a `.architecture.md` file to enforce project-specific guidelines.
- 📝 **Commit Message AI**: Automatically generates or improves commit messages based on the diff in "Conventional Commits" format.
- 🤖 **Multi-LLM Support**: Works with OpenAI (GPT-4) or local models via Ollama.
- ⚓ **Git Hooks**: Optional pre-commit and commit-msg hooks for automatic reviews and commit message validation.
- 🎨 **Developer-friendly CLI**: Clear, colorful output using `rich`.

## Installation + Configuration

First, create a virtual environment and activate it (recommended to avoid conflicts with system Python):

```bash
python -m venv venv
source venv/bin/activate
```

### Configuration

Create a `.env` file in the ARCHANGEL installation directory (or set environment variables):

```env
OPENAI_API_KEY=your_key_here
ARCHANGEL_PROVIDER=openai # or ollama
ARCHANGEL_MODEL=gpt-4-turbo-preview # or your local model (e.g., llama3)
OLLAMA_BASE_URL=http://localhost:11434
```

### Make command accessible in your shell

Then install the tool locally in editable mode to use the `archangel` command:

```bash
pip install -e .
```

## Usage

For a quick overview of all commands and options, use the built-in help:

```bash
archangel --help
```

### Architecture Rules

You can create a `.architecture.md` file in the root directory of your project to define specific rules for the AI to check. Example:

```markdown
- Controllers must not contain business logic.
- Services orchestrate domain logic.
- Repositories are the only classes that access persistence.
```

### 1. Perform Code Review
Go to your Git repository, stage your changes, and run the review:

```bash
git add .
archangel review
```

Use `--mock` for an instant demonstration without API configuration:
```bash
archangel review --mock
```

### 2. Generate Commit Message
Let ARCHANGEL suggest a suitable commit message for your staged changes:

```bash
archangel commit-msg
```

You can also improve an existing message:
```bash
archangel commit-msg -m "fix stuff"
```

### 3. Display System Information
Get an overview of ARCHANGEL's features and status:

```bash
archangel info
```

### 4. Install Git Hooks (Optional)
To have ARCHANGEL automatically check your changes before each commit and validate your commit messages, you can install Git hooks:

```bash
archangel install-hook
```

This installs:
- **pre-commit**: Runs `archangel review`.
- **commit-msg**: Checks the commit message for "Conventional Commits" format. If the format doesn't match, ARCHANGEL suggests an improved message that you can accept directly. Commits are not blocked in this process.

To remove the hooks:
```bash
archangel remove-hook
```
