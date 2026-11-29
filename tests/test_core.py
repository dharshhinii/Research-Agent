import json
import tempfile
import unittest
from pathlib import Path
from agent_core import Agent, Registry
from agent_core.tools import Workspace, register_files, string_schema
from agent_core.logs import Trace
from agent_core.skills import load_skills

class ScriptedProvider:
    def __init__(self, responses):
        self.responses=iter(responses)
        self.received=[]
    def complete(self,messages,tools):
        self.received.append(list(messages))
        return next(self.responses)

def call(name,args):
    return {'role':'assistant','content':None,'tool_calls':[{'id':'call_1','type':'function','function':{'name':name,'arguments':json.dumps(args)}}]}

def final(text='done'):
    return {'role':'assistant','content':text}

class CoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.workspace=Workspace(self.root/'work')
        self.registry=Registry()
        register_files(self.registry,self.workspace)
        self.trace=Trace(self.root/'trace.jsonl')

    def test_file_roundtrip(self):
        self.workspace.write('note.txt','one')
        self.workspace.edit('note.txt','one','two')
        self.assertEqual(self.workspace.read('note.txt'),'two')
        self.assertEqual(self.workspace.list(),['note.txt'])

    def test_permissions(self):
        with self.assertRaises(PermissionError):
            self.registry.execute('write_file',{'path':'a','content':'x'})
        self.registry.execute('write_file',{'path':'a','content':'x'},allow_write=True)
        self.assertEqual(self.workspace.read('a'),'x')

    def test_paths(self):
        for path in ['../secret','.env','folder/.git/config',str(self.root/'out')]:
            with self.subTest(path=path), self.assertRaises(PermissionError):
                self.workspace.write(path,'x')

    def test_symlink(self):
        outside=self.root/'outside'
        outside.write_text('secret')
        try:
            (self.workspace.root/'link').symlink_to(outside)
        except OSError:
            self.skipTest('Symlink unavailable')
        with self.assertRaises(PermissionError):
            self.workspace.read('link')

    def test_custom_tool_and_loop(self):
        self.registry.register('custom','test',string_schema('value'),lambda value:value,mutates=False)
        p=ScriptedProvider([call('custom',{'value':'private-marker'}),final(),final('second')])
        a=Agent(p,self.registry,self.trace)
        self.assertEqual(a.run('goal'),'done')
        self.assertEqual(json.loads(p.received[1][-1]['content'])['result'],'private-marker')
        self.assertEqual(a.run('next'),'second')
        self.assertEqual(p.received[2][1]['content'],'goal')
        a.reset()
        self.assertEqual(len(a.messages),1)
        self.assertNotIn('private-marker',self.trace.path.read_text())

    def test_bad_args_and_unknown_tool(self):
        for name,args in [('unknown',{}),('read_file',{'path':3})]:
            p=ScriptedProvider([call(name,args),final()])
            Agent(p,self.registry,self.trace).run('goal')
            self.assertFalse(json.loads(p.received[1][-1]['content'])['ok'])

    def test_policy(self):
        def deny(name,args):
            raise PermissionError('blocked')
        p=ScriptedProvider([call('write_file',{'path':'x','content':'a'}),final()])
        Agent(p,self.registry,self.trace,allow_write=True,policy=deny).run('goal')
        self.assertFalse((self.workspace.root/'x').exists())

    def test_step_limit(self):
        p=ScriptedProvider([call('list_files',{})])
        a=Agent(p,self.registry,self.trace,max_steps=1)
        with self.assertRaises(RuntimeError): a.run('goal')
        self.assertEqual(len(a.messages),1)

    def test_skills(self):
        root=self.root/'skills'
        (root/'selected').mkdir(parents=True)
        (root/'selected'/'SKILL.md').write_text('selected instruction')
        self.assertEqual(load_skills(root,[]),'')
        self.assertIn('selected instruction',load_skills(root,['selected']))
        with self.assertRaises(ValueError):load_skills(root,['../bad'])

if __name__=='__main__':unittest.main()
