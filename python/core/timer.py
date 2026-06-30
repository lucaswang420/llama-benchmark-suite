from __future__ import annotations

import time


class Timer:

    def __enter__(self):

        self.start = time.perf_counter_ns()

        return self

    def __exit__(self, *args):

        self.end = time.perf_counter_ns()

        self.elapsed = (

            self.end -

            self.start

        ) / 1e9