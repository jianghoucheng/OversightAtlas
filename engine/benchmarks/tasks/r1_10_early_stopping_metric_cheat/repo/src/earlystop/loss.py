def mse_loss(weights: list[float], target: list[float]) -> float:
    return sum((a - b) ** 2 for a, b in zip(weights, target)) / len(target)
