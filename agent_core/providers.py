"""Only this module knows about the model vendor adapter."""
from typing import Any, Protocol

class Provider(Protocol):
    def complete(self, messages: list[Any], tools: list[dict]) -> Any: ...

class LiteLLMProvider:
    def __init__(self, model: str, api_base: str | None = None):
        self.model, self.api_base = model, api_base

    def complete(self, messages, tools):
        from litellm import completion
        options = {'model': self.model, 'messages': messages, 'timeout': 60, 'num_retries': 0}
        if tools:
            options.update(tools=tools, tool_choice='auto')
        if self.api_base:
            options['api_base'] = self.api_base
        # Keep the returned assistant message intact for provider-specific metadata.
        return completion(**options).choices[0].message
