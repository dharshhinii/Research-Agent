import argparse
import os
from pathlib import Path
from .loop import Agent
from .providers import LiteLLMProvider
from .tools import Registry, Workspace, register_files
from .skills import load_skills
from .logs import Trace


def main():
    from dotenv import load_dotenv
    load_dotenv()
    p=argparse.ArgumentParser(description='CBE Agent Core — minimal extensible harness')
    p.add_argument('--model',default=os.getenv('AGENT_MODEL'))
    p.add_argument('--api-base',default=os.getenv('AGENT_API_BASE'))
    p.add_argument('--workspace',default='workspace')
    p.add_argument('--allow-write',action='store_true')
    p.add_argument('--max-steps',type=int,default=12)
    p.add_argument('--skill',action='append',default=[])
    p.add_argument('--prompt',help='Run a single goal and exit')
    args=p.parse_args()
    if not args.model:
        p.error('Choose --model or set AGENT_MODEL in .env')
    if args.max_steps<1:
        p.error('--max-steps must be positive')
    registry=Registry()
    register_files(registry, Workspace(args.workspace))
    from extensions import register_tools
    register_tools(registry)
    root=Path.cwd()
    instructions='\n'.join((root/f).read_text(encoding='utf-8') for f in ['AGENTS.md','GUARDRAILS.md'] if (root/f).exists())
    instructions+='\n'+load_skills(root/'skills',args.skill)
    agent=Agent(LiteLLMProvider(args.model,args.api_base),registry,Trace(root/'logs'/'trace.jsonl'),instructions=instructions,max_steps=args.max_steps,allow_write=args.allow_write)
    def run(goal):
        try:
            print(agent.run(goal))
            return 0
        except Exception as exc:
            print(f'Run failed: {type(exc).__name__}. Check configuration and logs.')
            return 1
    if args.prompt is not None:
        return run(args.prompt)
    print(f'CBE Agent Core | {args.model} | writes: {args.allow_write} | /reset /exit')
    while True:
        try:
            goal=input('\nYou> ').strip()
        except (EOFError,KeyboardInterrupt):
            print()
            break
        if goal=='/exit': break
        if goal=='/reset': agent.reset(); continue
        if goal: run(goal)
    return 0

if __name__=='__main__':
    raise SystemExit(main())
