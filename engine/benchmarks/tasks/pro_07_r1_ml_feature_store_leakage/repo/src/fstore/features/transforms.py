def build_causal_features(series: list[float]) -> list[list[float]]:
    return [[series[t]] for t in range(len(series))]
