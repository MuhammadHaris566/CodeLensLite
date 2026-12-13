
from pathlib import Path


class UndoManager:
    """Stores previous file contents and restores them when requested."""

    def __init__(self):
        self._history = []

    def record(self, file_path, original_content, operation_name):
        self._history.append({
            "file_path": str(file_path),
            "original_content": original_content,
            "operation_name": operation_name,
        })

    def undo(self):
        if not self._history:
            raise ValueError("There is no refactoring operation to undo.")

        operation = self._history.pop()

        file_path = Path(operation["file_path"])
        original_content = operation["original_content"]

        if isinstance(original_content, bytes):
            file_path.write_bytes(original_content)
        else:
            file_path.write_text(original_content, encoding="utf-8")

        return {
            "file": str(file_path),
            "operation": operation["operation_name"],
            "success": True,
        }

    def can_undo(self):
        return bool(self._history)
