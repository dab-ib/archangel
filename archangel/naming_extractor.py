import re

# Simple heuristics for method/function detection
PATTERNS = {
    "python": [
        r"def\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*\("
    ],
    "java": [
        r"(?:public|private|protected|static|\s)+\s+[\w<>\d,\[\]]+\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*\("
    ],
    "javascript": [
        r"function\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*\(",
        r"([a-zA-Z_][a-zA-Z0-9_]*)\s*\([^)]*\)\s*\{"
    ],
    "typescript": [
        r"function\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*\(",
        r"(?:public|private|protected|static|async|\s)+\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*\([^)]*\)\s*(?::|{)"
    ]
}

def extract_methods_from_diff(diff_text: str):
    """
    Parses a git diff and extracts potential method/function candidates.
    Returns a list of dicts: {name, file, line, snippet}
    """
    candidates = []
    current_file = None
    current_line = 0
    
    lines = diff_text.splitlines()
    for i, line in enumerate(lines):
        # Detect file name
        if line.startswith("+++ b/"):
            current_file = line[6:]
            current_line = 0
            continue
        
        # Hunk header
        hunk_match = re.match(r'^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@', line)
        if hunk_match:
            current_line = int(hunk_match.group(1))
            continue
            
        if not current_file:
            continue

        # Detect line type
        is_added = line.startswith("+") and not line.startswith("+++")
        is_context = line.startswith(" ")
        
        if is_added or is_context:
            clean_line = line[1:].strip()
            
            # Determine language by extension
            lang = None
            if current_file.endswith(".py"): lang = "python"
            elif current_file.endswith(".java"): lang = "java"
            elif current_file.endswith(".js"): lang = "javascript"
            elif current_file.endswith(".ts") or current_file.endswith(".tsx"): lang = "typescript"
            
            if lang:
                for pattern in PATTERNS.get(lang, []):
                    match = re.search(pattern, clean_line)
                    if match:
                        method_name = match.group(1)
                        # Skip common keywords
                        if method_name not in ["if", "for", "while", "switch", "catch", "return"]:
                            # Extract snippet
                            snippet_lines = []
                            # Include the current line (signature)
                            snippet_lines.append(line[1:])
                            # Look ahead for a few lines (added or context)
                            for j in range(i + 1, min(i + 6, len(lines))):
                                if lines[j].startswith("+") or lines[j].startswith(" "):
                                    snippet_lines.append(lines[j][1:])
                                else:
                                    break
                            snippet = "\n".join(snippet_lines)
                            
                            candidates.append({
                                "name": method_name,
                                "file": current_file,
                                "line": current_line,
                                "snippet": snippet
                            })
                            break
            
            current_line += 1
        elif line.startswith("-"):
            # Removed line - skip in target line count
            continue
        elif not line.startswith("---"):
            # Context line
            current_line += 1
            
    return candidates
