from pathlib import Path
from typing import Any
from ruamel.yaml import YAML


class ConfigManager:
    _instances: list["ConfigManager"] = []

    def __init__(self, path: str = "config.yaml") -> None:
        self.path = Path(path)
        self.yaml = YAML()
        self.yaml.preserve_quotes = True
        self.data: dict[str, Any] = {}
        self.reload()
        ConfigManager._instances.append(self)

    @classmethod
    def reload_all(cls) -> int:
        # Reloads every ConfigManager instance created so far. Returns count reloaded
        for instance in cls._instances:
            instance.reload()
        return len(cls._instances)

    def reload(self) -> dict[str, Any]:
        with self.path.open("r", encoding="utf-8") as file:
            loaded = self.yaml.load(file) or {}
        self.data = loaded if isinstance(loaded, dict) else {}
        return self.data

    def save(self) -> None:
        with self.path.open("w", encoding="utf-8") as file:
            self.yaml.dump(self.data, file)

    # -- Settings / properties helpers --

    def get_value(self, path: str, default: Any = None) -> Any:
        current: Any = self.data
        for part in path.split("."):
            if not isinstance(current, dict) or part not in current:
                return default
            current = current[part]
        return current

    def set_value(self, path: str, value: Any, *, save: bool = True) -> bool:
        """Updates an existing key only. Returns False if the key or path does not exist."""
        parts = path.split(".")
        current: Any = self.data

        for part in parts[:-1]:
            if not isinstance(current, dict) or part not in current:
                return False
            current = current[part]

        if not isinstance(current, dict) or parts[-1] not in current:
            return False

        current[parts[-1]] = value
        if save:
            self.save()
        return True

    # -- ID list helpers --

    def get_id_list(self, list_key: str) -> list[int] | None:
        raw = self.get_value(list_key, None)
        if not isinstance(raw, list):
            return None

        ids: list[int] = []
        for item in raw:
            try:
                ids.append(int(item))
            except (TypeError, ValueError):
                continue
        return ids

    def has_id(self, list_key: str, target_id: int) -> bool:
        items = self.get_id_list(list_key)
        if items is None:
            return False
        try:
            return int(target_id) in items
        except (TypeError, ValueError):
            return False

    def add_id(self, list_key: str, target_id: int) -> bool:
        """Adds an ID to an existing list if not already present. Returns True if added."""
        target_id = int(target_id)
        self.reload()
        items = self.get_value(list_key, None)
        if not isinstance(items, list):
            return False
        if target_id in items:
            return False
        items.append(target_id)
        self.save()
        return True

    def remove_id(self, list_key: str, target_id: int) -> bool:
        """Removes an ID from an existing list if present. Returns True if removed."""
        target_id = int(target_id)
        self.reload()
        items = self.get_value(list_key, None)
        if not isinstance(items, list) or target_id not in items:
            return False
        items.remove(target_id)
        self.save()
        return True