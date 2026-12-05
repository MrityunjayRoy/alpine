import uuid
from datetime import datetime

from alpine.client.client import LLMClient
from alpine.config.config import Config
from alpine.context.manager import ContextManager
from alpine.tools.registry import create_default_registry


class Session:
    def __init__(self, config: Config) -> None:
        self.config = config
        self.client = LLMClient(config=self.config)
        self.context_manager = ContextManager(self.config)
        self.tool_registry = create_default_registry(config)
        self.session_id = str(uuid.uuid4())
        self.created_at = datetime.now()
        self.updated_at = datetime.now()

        self._turn_count = 0

    def increment_turn(self) -> int:
        self._turn_count += 1
        self.updated_at = datetime.now()
        return self._turn_count
