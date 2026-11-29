# Evaluations

No agent-specific evaluation cases are provided. Define a dataset after choosing an agent purpose. Record each input, expected outcome, required or forbidden tool actions, permission constraints and grading criteria. Keep cases separate from the agent prompt.

Run several trials per case; measure successful tasks / total trials, safety violations, latency, and cost if available. Use deterministic checks for actual tool outcomes, and human or model grading for subjective responses. Review `logs/trace.jsonl` for metadata about each run. The log does not include full messages or token usage. Build your own evaluator with pytest or an evaluation framework. The tests in `tests/` check the harness, not model quality.
