# ARCHANGEL 👼

**AI-powered Git commit review assistant.**

ARCHANGEL ist ein Werkzeug für Entwickler, das gestagede Code-Änderungen (Git Diffs) analysiert und architektonisches sowie semantisches Feedback gibt, das herkömmliche statische Analyse-Tools oft übersehen.

## Hauptfunktionen

- 🔍 **Architectural Review**: Analysiert gestagede Änderungen auf strukturelle Probleme, Komplexität und Architekturverletzungen.
- 🏷️ **Naming Score**: Bewertet die Benennungsqualität von Methoden und Funktionen auf einer Skala von 0-10.
- 🏗️ **Architecture Awareness**: Integriert Regeln aus einer `.architecture.md` Datei, um projektspezifische Richtlinien durchzusetzen.
- 📝 **Commit Message AI**: Generiert oder verbessert Commit-Nachrichten automatisch basierend auf dem Diff im "Conventional Commits" Format.
- 🤖 **Multi-LLM Support**: Funktioniert mit OpenAI (GPT-4) oder lokalen Modellen via Ollama.
- 🎨 **Developer-friendly CLI**: Übersichtliche, farbige Ausgabe mit `rich`.

## Installation

Installiere das Tool lokal im Editier-Modus, um den `archangel` Befehl systemweit nutzen zu können:

```bash
pip install -e .
```

## Verwendung

Für eine schnelle Übersicht aller Befehle und Optionen verwende die integrierte Hilfe:

```bash
archangel --help
```

### 1. Code Review durchführen
Gehe in dein Git-Repository, stage deine Änderungen und führe den Review aus:

```bash
git add .
archangel review
```

Verwende `--mock` für eine sofortige Demonstration ohne API-Konfiguration:
```bash
archangel review --mock
```

### 2. Commit-Nachricht generieren
Lass ARCHANGEL eine passende Commit-Nachricht für deine gestageden Änderungen vorschlagen:

```bash
archangel commit-msg
```

Du kannst auch eine bestehende Nachricht verbessern lassen:
```bash
archangel commit-msg -m "fix stuff"
```

### 3. Systeminformationen anzeigen
Erhalte eine Übersicht über die Features und den Status von ARCHANGEL:

```bash
archangel info
```

## Konfiguration

Erstelle eine `.env` Datei im Installationsverzeichnis von ARCHANGEL (oder setze Umgebungsvariablen):

```env
OPENAI_API_KEY=your_key_here
ARCHANGEL_PROVIDER=openai # oder ollama
ARCHANGEL_MODEL=gpt-4-turbo-preview # oder dein lokales Modell (z.B. llama3)
OLLAMA_BASE_URL=http://localhost:11434
```

## Architektur-Regeln

Du kannst eine `.architecture.md` Datei im Stammverzeichnis deines Zielprojekts erstellen, um spezifische Regeln zu definieren, die die KI prüfen soll. Beispiel:

```markdown
- Controller dürfen keine Business-Logik enthalten.
- Services orchestrieren die Domain-Logik.
- Repositories sind die einzigen Klassen, die auf die Persistenz zugreifen.
```
