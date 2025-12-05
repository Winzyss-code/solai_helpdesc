import time


class MetricsStore:
    def __init__(self):
        self.response_times = []
        self.wrong_routing_count = 0

    def record_response_time(self, duration: float):
        self.response_times.append(duration)

    def avg_response_time(self):
        if not self.response_times:
            return 0.0
        return sum(self.response_times) / len(self.response_times)

    def mark_wrong_routing(self):
        self.wrong_routing_count += 1


class Timer:
    def __init__(self, metrics: MetricsStore):
        self.metrics = metrics
        self.start = None

    def __enter__(self):
        self.start = time.time()
        return self

    def __exit__(self, exc_type, exc, tb):
        duration = time.time() - self.start
        self.metrics.record_response_time(duration)




