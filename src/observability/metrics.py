

from dataclasses import dataclass


@dataclass
class WorkflowMetrics:
    total_runs: int = 0
    successful_runs: int = 0
    failed_runs: int = 0
    total_revisions: int = 0
    total_tokens: int = 0
    total_cost: float = 0.0

    @property
    def success_rate(self) -> float:
        if self.total_runs == 0:
            return 0.0

        return self.successful_runs / self.total_runs

    @property
    def average_revisions(self) -> float:
        if self.total_runs == 0:
            return 0.0

        return self.total_revisions / self.total_runs