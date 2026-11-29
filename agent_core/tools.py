"""Explicit tool registry and bounded, workspace-local text tools."""
from dataclasses import dataclass
from pathlib import Path
from typing import Callable
import json
from jsonschema import validate

@dataclass
class Tool:
    schema: dict
    handler: Callable
    mutates: bool

class Registry:
    def __init__(self):
        self.tools: dict[str, Tool] = {}

    def register(self, name: str, description: str, parameters: dict, handler: Callable, *, mutates: bool = True):
        if name in self.tools:
            raise ValueError(f'Duplicate tool: {name}')
        self.tools[name] = Tool({'type': 'function', 'function': {'name': name, 'description': description, 'parameters': parameters}}, handler, mutates)

    def schemas(self):
        return [t.schema for t in self.tools.values()]

    def execute(self, name, arguments, *, allow_write=False):
        if name not in self.tools:
            raise ValueError('Unknown tool')
        tool = self.tools[name]
        if tool.mutates and not allow_write:
            raise PermissionError('Mutating tools are disabled; restart with --allow-write if appropriate')
        if not isinstance(arguments, dict):
            raise ValueError('Tool arguments must be an object')
        validate(arguments, tool.schema['function']['parameters'])
        return tool.handler(**arguments)

MAX_BYTES = 64 * 1024
BLOCKED = {'.git', '.env', '.ssh', '.aws', '.config', 'secrets', '.venv'}

class Workspace:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def path(self, name):
        relative = Path(name)
        if relative.is_absolute() or '..' in relative.parts or not relative.parts:
            raise PermissionError('Only relative workspace paths are allowed')
        candidate = self.root / relative
        for part in [relative, *relative.parents]:
            if (self.root / part).is_symlink():
                raise PermissionError('Symlinks are not allowed')
        p = candidate.resolve()
        if not p.is_relative_to(self.root) or p == self.root:
            raise PermissionError('Outside workspace')
        if any(x.lower() in BLOCKED or x.lower().startswith('.env.') or x.lower().endswith(('.pem', '.key', '.p12')) for x in relative.parts):
            raise PermissionError('Restricted path')
        return p

    def read(self, path):
        p = self.path(path)
        if not p.is_file():
            raise ValueError('Not a regular file')
        with p.open('rb') as f:
            content = f.read(MAX_BYTES + 1)
        if len(content) > MAX_BYTES:
            raise ValueError('File exceeds text size limit')
        return content.decode('utf-8')

    def write(self, path, content):
        p = self.path(path)
        if len(content.encode('utf-8')) > MAX_BYTES:
            raise ValueError('Content exceeds text size limit')
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding='utf-8')
        return {'written': path}

    def edit(self, path, old_text, new_text):
        content = self.read(path)
        if not old_text or content.count(old_text) != 1:
            raise ValueError('old_text must match exactly once')
        return self.write(path, content.replace(old_text, new_text, 1))

    def list(self, path='.'):
        p = self.root if path == '.' else self.path(path)
        if not p.is_dir():
            raise ValueError('Not a directory')
        results = []
        for entry in p.iterdir():
            try:
                self.path(str(entry.relative_to(self.root)))
            except PermissionError:
                continue
            results.append(entry.name + ('/' if entry.is_dir() else ''))
            if len(results) >= 100:
                break
        return sorted(results)

def string_schema(*names, optional=()):
    return {'type':'object','properties':{n:{'type':'string'} for n in names},'required':[n for n in names if n not in optional], 'additionalProperties':False}

def register_files(registry, workspace):
    registry.register('read_file','Read a UTF-8 text file in the workspace.',string_schema('path'),workspace.read,mutates=False)
    registry.register('write_file','Create or replace a workspace text file.',string_schema('path','content'),workspace.write)
    registry.register('edit_file','Replace one exact occurrence of text in a workspace file.',string_schema('path','old_text','new_text'),workspace.edit)
    registry.register('list_files','List a workspace directory; path defaults to dot.',string_schema('path',optional=('path',)),workspace.list,mutates=False)
