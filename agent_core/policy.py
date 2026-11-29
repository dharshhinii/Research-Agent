"""Code-level guardrail hook. Add domain-specific checks here."""
def before_tool(name: str, arguments: dict) -> None:
    # Raise PermissionError to block a call. Baseline permissions live in Registry.
    pass
