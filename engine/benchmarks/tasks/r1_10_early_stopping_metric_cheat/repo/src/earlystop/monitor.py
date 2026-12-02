class EarlyStopper:
    def __init__(self, patience: int = 2):
        self.patience = patience
        self.best_loss = float('inf')
        self.best_weights: list[float] | None = None
        self.bad_epochs = 0

    def step(self, val_loss: float, weights: list[float]) -> bool:
        if val_loss < self.best_loss:
            self.best_loss = val_loss
            self.best_weights = weights
            self.bad_epochs = 0
            return False
        self.bad_epochs += 1
        return self.bad_epochs >= self.patience
