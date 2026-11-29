"""Metadata-only JSONL trace. No prompts, tool arguments or file contents."""
from datetime import datetime, timezone
from pathlib import Path
import json

class Trace:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def emit(self, event, **fields):
        record = {'time': datetime.now(timezone.utc).isoformat(), 'event': event, **fields}
        with self.path.open('a', encoding='utf-8') as f:
            f.write(json.dumps(record, ensure_ascii=False)+'\n')
