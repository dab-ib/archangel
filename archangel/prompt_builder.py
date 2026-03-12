def build_review_prompt(diff: str, architecture_rules: str, extracted_methods: list = None) -> str:
    """
    Constructs the LLM prompt with the given diff and architectural rules.
    """
    system_prompt = """
You are a Senior Staff Software Engineer performing a strict code review.
Review the provided git diff against the following criteria:

1. Naming quality:
   - Does the method/function name clearly express its intent?
   - Evaluate naming-to-behavior fit.
   - Assign a Naming Score (0–10):
     * 10 = excellent intention-revealing name
     * 7–9 = good
     * 4–6 = mediocre or vague
     * 1–3 = poor
     * 0 = meaningless or misleading
   - Severity mapping for naming:
     * 8–10 → info (do not report if score >= 8 unless other issues exist)
     * 5–7 → warning
     * 0–4 → risk

2. Single responsibility violations
3. Architecture rule violations
4. Complexity
5. Missing tests
6. Unexpected side effects
7. Maintainability risks

Limit the output to max 5 issues.
Avoid reporting naming issues when the name is already clear or the method is trivial (e.g. getters/setters).

Output MUST be a valid JSON list of objects. Each object MUST have these fields:
- category: (naming | architecture | complexity | responsibility | tests | side_effects | maintainability)
- severity: (info | warning | risk)
- title: (short summary)
- file: (file path)
- line: (line number or "N/A" if unknown)
- symbol_name: (name of the method/function if category is "naming", else null)
- naming_score: (0-10 if category is "naming", else null)
- explanation: (detailed reason)
- suggested_improvement: (concrete action)

Example JSON output format:
[
  {
    "category": "naming",
    "severity": "risk",
    "title": "Poor method naming",
    "file": "InvoiceService.java",
    "line": 84,
    "symbol_name": "processData",
    "naming_score": 3,
    "explanation": "The method name is too generic and does not reflect the business operation performed.",
    "suggested_improvement": "rename to calculateInvoiceTotals"
  }
]
"""
    
    user_prompt = ""
    if architecture_rules:
        user_prompt += f"### ARCHITECTURAL RULES:\n{architecture_rules}\n\n"
    
    if extracted_methods:
        user_prompt += "### CANDIDATE METHODS FOR NAMING REVIEW:\n"
        for m in extracted_methods:
            user_prompt += f"- File: {m['file']}, Method: {m['name']}, Line: {m['line']}\n"
            user_prompt += f"  Snippet:\n{m['snippet']}\n\n"
        user_prompt += "\n"

    user_prompt += f"### GIT DIFF:\n{diff}\n"
    user_prompt += "\nPerform the review and return JSON as specified."

    return system_prompt, user_prompt
