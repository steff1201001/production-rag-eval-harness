"""Token and cost estimation used by the service and evaluation harness."""

from __future__ import annotations

import re

from rag_service.config import Settings
from rag_service.schemas import TokenUsage

_TOKEN_RE = re.compile(r"\w+|[^\w\s]", re.UNICODE)


def estimate_tokens(text: str) -> int:
    """Approximate GPT-style tokens from words and punctuation."""
    if not text:
        return 0
    pieces = _TOKEN_RE.findall(text)
    # Subword models typically emit more tokens than whitespace words.
    return max(1, int(round(len(pieces) * 1.3)))


def estimate_cost_usd(prompt_tokens: int, completion_tokens: int, settings: Settings) -> float:
    input_cost = (prompt_tokens / 1_000_000) * settings.input_cost_per_million
    output_cost = (completion_tokens / 1_000_000) * settings.output_cost_per_million
    return round(input_cost + output_cost, 8)


def build_usage(
    prompt: str,
    completion: str,
    settings: Settings,
    *,
    model: str,
    provider: str,
) -> TokenUsage:
    prompt_tokens = estimate_tokens(prompt)
    completion_tokens = estimate_tokens(completion)
    return TokenUsage(
        prompt_tokens=prompt_tokens,
        completion_tokens=completion_tokens,
        total_tokens=prompt_tokens + completion_tokens,
        estimated_cost_usd=estimate_cost_usd(prompt_tokens, completion_tokens, settings),
        model=model,
        provider=provider,
    )
