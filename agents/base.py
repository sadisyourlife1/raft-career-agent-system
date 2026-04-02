from abc import ABC, abstractmethod
from typing import Dict, Any
from utils.llm_client import LLMClient


class BaseAgent(ABC):
    def __init__(self, llm: LLMClient):
        self.llm = llm

    @abstractmethod
    def get_system_prompt(self) -> str:
        pass

    @abstractmethod
    def get_user_prompt(self, context: Dict[str, Any]) -> str:
        pass

    def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        sys_prompt = self.get_system_prompt()
        user_prompt = self.get_user_prompt(context)
        return self.llm.ask_json(sys_prompt, user_prompt)
