from dataclasses import dataclass
from typing import Callable

@dataclass
class Job:
    job_id: str
    fn: Callable[[], object]
