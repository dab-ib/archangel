from archangel.git_utils import format_diff_with_line_numbers

def build_review_prompt(
    diff: str,
    architecture_rules: str,
    extracted_methods: list = None,
    review_scope: str = "staged changes",
    max_issues: int = 5
) -> str:
    """
    Constructs the LLM prompt with the given diff and architectural rules.
    """
    # Annotate diff with line numbers
    diff_annotated = format_diff_with_line_numbers(diff)

    system_prompt = f"""
You are a Senior Staff Software Engineer performing a strict code review.
Review the provided git diff for {review_scope} against the following criteria:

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

Limit the output to max {max_issues} issues.
Avoid reporting naming issues when the name is already clear or the method is trivial (e.g. getters/setters).

Output MUST be a valid JSON list of objects. Each object MUST have these fields:
- category: (naming | architecture | complexity | responsibility | tests | side_effects | maintainability)
- severity: (info | warning | risk)
- title: (short summary)
- file: (file path)
- line: (line number from the provided annotated diff)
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
        user_prompt += "### CANDIDATE METHODS FOR NAMING REVIEW (with line numbers):\n"
        for m in extracted_methods:
            user_prompt += f"- File: {m['file']}, Method: {m['name']}, Line: {m['line']}\n"
            user_prompt += f"  Snippet:\n{m['snippet']}\n\n"
        user_prompt += "\n"

    user_prompt += f"### GIT DIFF (annotated with line numbers):\n{diff_annotated}\n"
    user_prompt += "\nPerform the review and return JSON as specified."

    return system_prompt, user_prompt

def build_commit_msg_prompt(diff: str, staged_files: list, arch_rules: str = None, current_msg: str = None) -> tuple:
    """
    Constructs the prompt for generating a commit message.
    """
    system_prompt = """
You are a Senior Staff Software Engineer writing clean, professional git commit messages.
Your task is to analyze the provided git diff and generate a high-quality commit message.

Follow the **Conventional Commits** format:
<type>(<scope>): <short description>

Optional bullet list describing the changes.

Types:
- feat: A new feature
- fix: A bug fix
- refactor: A code change that neither fixes a bug nor adds a feature
- docs: Documentation only changes
- test: Adding missing tests or correcting existing tests
- chore: Changes to the build process or auxiliary tools and libraries
- perf: A code change that improves performance

Rules:
- The title must be max 72 characters.
- Use the imperative, present tense: "change" not "changed" nor "changes".
- The scope should be a noun representing a section of the codebase (e.g., billing, auth, logic).
- Bullet points should be concise and explain 'what' and 'why'.

Output MUST be a valid JSON object with the following fields:
- type: (feat | fix | refactor | docs | test | chore | perf)
- scope: (string or null)
- title: (short description)
- body: (list of strings for bullet points)

Example:
{
  "type": "feat",
  "scope": "invoice",
  "title": "add discount calculation to invoice totals",
  "body": [
    "introduce calculateDiscount() in InvoiceService",
    "update controller response structure",
    "adjust invoice total calculation"
  ]
}
"""
    user_prompt = f"### STAGED FILES:\n{', '.join(staged_files)}\n\n"
    
    if arch_rules:
        user_prompt += f"### ARCHITECTURE CONTEXT:\n{arch_rules}\n\n"
        
    if current_msg:
        user_prompt += f"### CURRENT COMMIT MESSAGE (to be improved):\n{current_msg}\n\n"
        
    user_prompt += f"### GIT DIFF:\n{diff}\n\n"
    user_prompt += "Generate the commit message and return JSON as specified."
    
    return system_prompt, user_prompt
