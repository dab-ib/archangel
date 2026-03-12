# ARCHANGEL

AI-powered Git commit review assistant.

## Features

- **Architectural Diff Review**: Analyzes staged changes and provides architectural feedback.
- **Architecture Awareness**: Integrates with `.architecture.md` to enforce custom project rules.
- **Multi-LLM Support**: Works with OpenAI and local models via Ollama.
- **Developer-friendly CLI**: Uses `rich` for clean, colored output.

## Installation

Du kannst das Tool lokal im Editier-Modus installieren, um den `archangel` Befehl überall nutzen zu können:

```bash
pip install -e .
```

## Usage

Gehe in das Verzeichnis deines Projekts (z.B. das Demo-Projekt):

```bash
cd ../archangel-demo
```

Stelle sicher, dass du Änderungen gestaged hast:
```bash
git add .
```

Führe den Review aus:
```bash
archangel review
```

Für Demonstrationszwecke kannst du das Mock-Flag verwenden:
```bash
archangel review --mock
```

## Configuration

Set environment variables in a `.env` file:

```env
OPENAI_API_KEY=your_key_here
ARCHANGEL_PROVIDER=openai # or ollama
ARCHANGEL_MODEL=gpt-4-turbo-preview # or your local model name
OLLAMA_BASE_URL=http://localhost:11434
```

## Architecture Rules

Create a `.architecture.md` file in your project root to define custom rules for the AI to check.
