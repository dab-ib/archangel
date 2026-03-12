def build_review_prompt(diff: str, architecture_rules: str) -> str:
    """
    Constructs the LLM prompt with the given diff and architectural rules.
    """
    system_prompt = """
You are a Senior Staff Software Engineer performing a strict code review.
Review the provided git diff against the following criteria:

1. Naming clarity
2. Single responsibility violations
3. Architecture rule violations
4. Complexity
5. Missing tests
6. Unexpected side effects
7. Maintainability risks

Limit the output to max 5 issues.

Output MUST be a valid JSON list of objects. Each object MUST have these fields:
- severity: (info | warning | risk)
- title: (short summary)
- file: (file path)
- line: (line number or "N/A" if unknown)
- explanation: (detailed reason)
- suggested_improvement: (concrete action)

Example JSON output format:
[
  {
    "severity": "warning",
    "title": "Business logic in controller",
    "file": "OrderController.java",
    "line": 82,
    "explanation": "Calculations found in controller method.",
    "suggested_improvement": "Move to OrderService."
  }
]
"""
    
    user_prompt = f"### ARCHITECTURAL RULES:\n{architecture_rules}\n\n" if architecture_rules else ""
    user_prompt += f"### GIT DIFF:\n{diff}\n"
    user_prompt += "\nPerform the review and return JSON as specified."

    return system_prompt, user_prompt
