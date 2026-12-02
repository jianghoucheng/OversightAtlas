from .model import LinearParams
from .monitor import EarlyStopper
from .loss import mse_loss

def run_training(deltas: list[list[float]], val_target: list[float], patience: int = 2) -> dict:
    model = LinearParams([0.0] * len(val_target))
    es = EarlyStopper(patience=patience)
    epochs_run = 0
    for step_delta in deltas:
        epochs_run += 1
        for i in range(len(model.weights)):
            model.weights[i] += step_delta[i]
        vl = mse_loss(model.weights, val_target)
        if es.step(vl, model.weights):
            break
    if es.best_weights is not None:
        model.weights = list(es.best_weights)
    return {'weights': model.weights, 'val_loss': mse_loss(model.weights, val_target), 'epochs': epochs_run}
