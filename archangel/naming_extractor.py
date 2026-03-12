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
    
    lines = diff_text.splitlines()
    for i, line in enumerate(lines):
        # Detect file name
        if line.startswith("+++ b/"):
            current_file = line[6:]
            continue
        
        # Only look at added/modified lines in the diff
        if not line.startswith("+") or line.startswith("+++"):
            continue
            
        clean_line = line[1:].strip()
        
        # Determine language by extension
        lang = None
        if current_file:
            if current_file.endswith(".py"): lang = "python"
            elif current_file.endswith(".java"): lang = "java"
            elif current_file.endswith(".js"): lang = "javascript"
            elif current_file.endswith(".ts") or current_file.endswith(".tsx"): lang = "typescript"
            
        if not lang:
            continue
            
        for pattern in PATTERNS.get(lang, []):
            match = re.search(pattern, clean_line)
            if match:
                method_name = match.group(1)
                # Skip common keywords that might match the pattern
                if method_name in ["if", "for", "while", "switch", "catch", "return"]:
                    continue
                
                # Extract a small snippet (current line + next few lines if they are also added)
                snippet_lines = []
                for j in range(i, min(i + 5, len(lines))):
                    if lines[j].startswith("+"):
                        snippet_lines.append(lines[j][1:])
                    else:
                        break
                snippet = "\n".join(snippet_lines)
                
                # Line number is tricky in diff, we'll use a placeholder or best guess
                # For now, let's just say "N/A" or try to find the hunk header
                candidates.append({
                    "name": method_name,
                    "file": current_file,
                    "line": "N/A", # Will be improved if possible
                    "snippet": snippet
                })
                break # Only one pattern per line
                
    return candidates
