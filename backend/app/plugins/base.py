#ASTROLoger/backend/app/plugins/base.py
from abc import ABC, abstractmethod
from typing import Dict, Any
from fastapi import APIRouter

class BasePlugin(ABC):
    def __init__(self, plugin_name: str, manifest: Dict[str, Any]):
        self.name = plugin_name
        self.manifest = manifest
        self.router = APIRouter(prefix=f"/plugins/{plugin_name}", tags=[f"plugin_{plugin_name}"])

    @abstractmethod
    def get_routes(self) -> APIRouter:
        return self.router

    def on_load(self):
        pass

    def on_enable(self):
        pass

    def on_disable(self):
        pass