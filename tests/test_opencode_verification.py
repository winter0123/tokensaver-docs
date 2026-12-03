import importlib.util,json,tempfile,unittest
from pathlib import Path
spec=importlib.util.spec_from_file_location('verify_opencode',Path(__file__).resolve().parents[1]/'scripts/verify_opencode.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)

class HostVerificationTests(unittest.TestCase):
    def check(self,lines):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)/'events';p.write_text('\n'.join(lines));return module.inspect_events(p)

    def test_counts_actual_mcp_results_without_retaining_tool_inputs(self):
        events=[{'type':'tool_use','part':{'tool':'tokensaver-docs_prepare_documents','state':{'status':'completed','input':{'source':'/private/user/secret.html','output':'/private/user/output'},'output':json.dumps({'status':'ready','ai_calls':count})}}} for count in (5,0)]
        calls=self.check([json.dumps(e) for e in events])
        self.assertEqual([r['ai_calls'] for r in calls],[5,0])
        self.assertNotIn('input',calls[0])
        self.assertNotIn('/private/user',json.dumps(calls))

    def test_public_report_excludes_local_paths(self):
        report=module.build_public_report(
            'nvidia/model:free','OpenCode 1.2.3',0,
            [{'tool':'tokensaver_docs_prepare','status':'ready','ai_calls':5},
             {'tool':'tokensaver_docs_prepare','status':'ready','ai_calls':0}],
        )
        self.assertTrue(report['passed'])
        self.assertNotIn('directory',report)
        self.assertNotIn('plugin',report)
        self.assertNotIn('/Users/',json.dumps(report))
        self.assertNotIn('/private/',json.dumps(report))

    def test_cli_fallback_is_not_success(self):
        with self.assertRaisesRegex(ValueError,'fallback'):
            self.check([json.dumps({'type':'tool_use','part':{'tool':'shell','state':{'status':'completed'}}})])

    def test_unexpected_mcp_tool_is_not_ignored(self):
        event={'type':'tool_use','part':{'tool':'tokensaver_docs_context','state':{'status':'completed','input':{},'output':'{}'}}}
        with self.assertRaisesRegex(ValueError,'unexpected tool or MCP'):
            self.check([json.dumps(event)])

    def test_unexpected_host_tool_is_not_ignored(self):
        event={'type':'tool_use','part':{'tool':'some_other_tool','state':{'status':'completed','input':{},'output':'{}'}}}
        with self.assertRaisesRegex(ValueError,'unexpected tool or MCP'):
            self.check([json.dumps(event)])

    def test_invalid_ai_call_count_is_rejected(self):
        event={'type':'tool_use','part':{'tool':'tokensaver_docs_prepare','state':{'status':'completed','output':json.dumps({'status':'ready','ai_calls':True})}}}
        with self.assertRaisesRegex(ValueError,'AI-call count'):
            self.check([json.dumps(event)])

    def test_non_object_log_events_are_rejected(self):
        with self.assertRaisesRegex(ValueError,'Malformed host event'):
            self.check(['[]'])

    def test_damaged_logs_are_rejected(self):
        with self.assertRaises(json.JSONDecodeError):self.check(['{"type":'])
