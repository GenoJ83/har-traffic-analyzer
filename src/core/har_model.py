class HarEntry:
    def __init__(self, url: str, status_code: int, response_size: int, duration_ms: float):
        self.url = url
        self.status_code = status_code
        self.response_size = response_size
        self.duration_ms = duration_ms

    def is_slow(self, threshold_ms: float = 500.0) -> bool:
        return self.duration_ms > threshold_ms
