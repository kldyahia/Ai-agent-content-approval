def token_reduction(baseline_tokens: int, toon_tokens: int) -> float:
    if baseline_tokens == 0:
        return 0.0

    return (
        (baseline_tokens - toon_tokens)
        / baseline_tokens
        * 100
    )