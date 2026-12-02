class EventBuffer:
    def __init__(self): self.items = []
    def push(self, item: dict): self.items.append(item)
