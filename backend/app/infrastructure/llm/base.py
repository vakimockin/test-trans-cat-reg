from abc import ABC, abstractmethod


class BaseLLMProvider(ABC):
    @abstractmethod
    def categorize(self, transaction: dict) -> dict:
        raise NotImplementedError
