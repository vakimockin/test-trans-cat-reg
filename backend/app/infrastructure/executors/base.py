from abc import ABC, abstractmethod


class BaseExecutor(ABC):
    name = "base"

    @abstractmethod
    def run(self) -> list[dict]:
        raise NotImplementedError
