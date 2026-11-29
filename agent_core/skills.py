"""Load only skills explicitly selected by the human operator."""
from pathlib import Path
import re

def load_skills(root: Path, names: list[str]) -> str:
    blocks = []
    for name in names:
        if not re.fullmatch(r'[a-zA-Z0-9_-]+', name):
            raise ValueError('Invalid skill name')
        path = root / name / 'SKILL.md'
        if not path.resolve().is_relative_to(root.resolve()):
            raise ValueError('Skill outside skill directory')
        with path.open('rb') as f:
            data = f.read(16385)
        if len(data) > 16384:
            raise ValueError('Skill exceeds size limit')
        blocks.append(f'\n--- Skill: {name} ---\n'+data.decode('utf-8'))
    return '\n'.join(blocks)
