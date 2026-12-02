class RingBuffer:
    def __init__(self, cap: int):
        self.cap = cap
        self.buf: list[float] = []
    def push(self, v: float) -> None:
        self.buf.append(v)
        if len(self.buf) > self.cap:
            self.buf.pop(0)
