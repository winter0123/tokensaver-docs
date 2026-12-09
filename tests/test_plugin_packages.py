import json
import os
import platform
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tokensaver_docs import __version__

ROOT = Path(__file__).resolve().parent.parent


class PluginPackagingTests(unittest.TestCase):
    def test_runtime_version_pins_match_distribution_version(self):
        version = __version__
        self.assertEqual(json.loads((ROOT/'marketplace-plugin/.claude-plugin/plugin.json').read_text())['version'], version)
        self.assertEqual(json.loads((ROOT/'marketplace-plugin/.codex-plugin/plugin.json').read_text())['version'], version)
        self.assertEqual(json.loads((ROOT/'plugins/opencode/package.json').read_text())['version'], version)
        checks = {
            'plugins/opencode/runtime.js': f"const VERSION = 'v{version}';",
            'plugins/opencode/scripts/run.sh': f'version=v{version}',
            'plugins/opencode/scripts/run.ps1': f"$version = 'v{version}'",
            'marketplace-plugin/scripts/run.sh': f'version=v{version}',
            'marketplace-plugin/scripts/run.ps1': f"$version = 'v{version}'",
            'marketplace-plugin/scripts/codex-hook.sh': f'$base/v{version}/darwin-$cpu',
            'marketplace-plugin/scripts/codex-hook.ps1': f"'v{version}\\win32-x64",
        }
        for path, expected in checks.items():
            with self.subTest(path=path):
                self.assertIn(expected, (ROOT/path).read_text(encoding='utf-8'))

    def test_marketplace_skill_prioritizes_automatic_document_routing(self):
        manifest = json.loads((ROOT/'marketplace-plugin/.codex-plugin/plugin.json').read_text())
        skill = (ROOT/'marketplace-plugin/skills/tokensaver-docs/SKILL.md').read_text(encoding='utf-8')
        description = skill.split('---', 2)[1]
        self.assertIn('ALWAYS use for questions, comparisons, summaries', description)
        self.assertIn('## Automatic document routing', skill)
        self.assertIn('the user does not need to mention TokenSaver Docs', skill)
        self.assertIn('run `context` on the named file before answering', skill)
        self.assertIn('Do not read the original file or attachment with generic filesystem/search tools as a fallback', skill)
        self.assertEqual(manifest['skills'], './skills/')
        self.assertEqual(manifest['hooks'], './hooks/hooks.json')
        hooks = json.loads((ROOT/'marketplace-plugin/hooks/hooks.json').read_text())['hooks']
        handler = hooks['UserPromptSubmit'][0]['hooks'][0]
        self.assertIn('codex-hook.sh', handler['command'])
        self.assertIn('codex-hook.ps1', handler['commandWindows'])
        self.assertEqual(hooks['PreToolUse'][0]['matcher'], 'Bash')
        self.assertTrue((ROOT/'marketplace-plugin/scripts/codex-hook.sh').is_file())
        self.assertTrue((ROOT/'marketplace-plugin/scripts/codex-hook.ps1').is_file())

    @unittest.skipIf(os.name == 'nt', 'tests the POSIX Codex hook; Windows uses PowerShell')
    def test_marketplace_codex_hook_skips_cold_unrelated_prompts_and_routes_documents(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            scripts = root/'scripts'
            scripts.mkdir()
            capture = root/'captured.json'
            launcher = scripts/'run.sh'
            launcher.write_text(f'#!/bin/sh\ncat > "{capture}"\nprintf \'{{"status":"ran"}}\\n\'\n')
            # The packaged launcher is intentionally non-executable; the hook
            # must invoke it through sh instead of relying on its mode bit.
            hook = ROOT/'marketplace-plugin/scripts/codex-hook.sh'
            env = {**os.environ, 'PLUGIN_ROOT':str(root), 'TOKENSAVER_DOCS_RUNTIME_HOME':str(root/'cache')}
            event = json.dumps({'hook_event_name':'UserPromptSubmit','cwd':str(root),'prompt':'What is two plus two?'})
            skipped = subprocess.run(['sh',str(hook)],input=event,text=True,capture_output=True,env=env,check=True)
            self.assertEqual(skipped.stdout.strip(),'{}')
            self.assertFalse(capture.exists())
            event = json.dumps({'hook_event_name':'PreToolUse','cwd':str(root),'tool_name':'Bash','tool_input':{'command':'nl -ba policy.md'}})
            skipped = subprocess.run(['sh',str(hook)],input=event,text=True,capture_output=True,env=env,check=True)
            self.assertEqual(skipped.stdout.strip(),'{}')
            self.assertFalse(capture.exists())
            event = json.dumps({'hook_event_name':'UserPromptSubmit','cwd':str(root),'prompt':'What is the deadline in policy.md?'})
            routed = subprocess.run(['sh',str(hook)],input=event,text=True,capture_output=True,env=env,check=True)
            self.assertIn('ran',routed.stdout)
            self.assertEqual(json.loads(capture.read_text()),json.loads(event))
            cpu = 'arm64' if platform.machine().lower() in ('arm64','aarch64') else 'x64'
            cached = root/f'cache/v{__version__}'/f'darwin-{cpu}'/'bin/tokensaver-docs'
            cached.parent.mkdir(parents=True)
            cached.touch()
            cached.chmod(0o755)
            capture.unlink()
            event = json.dumps({'hook_event_name':'UserPromptSubmit','cwd':str(root),'prompt':'Then what about it?'})
            subprocess.run(['sh',str(hook)],input=event,text=True,capture_output=True,env=env,check=True)
            self.assertTrue(capture.is_file())
            capture.unlink()
            event = json.dumps({'hook_event_name':'UserPromptSubmit','cwd':str(root),'prompt':'What is two plus two?'})
            skipped = subprocess.run(['sh',str(hook)],input=event,text=True,capture_output=True,env=env,check=True)
            self.assertEqual(skipped.stdout.strip(),'{}')
            self.assertFalse(capture.exists())
            event = json.dumps({'hook_event_name':'PreToolUse','cwd':str(root),'tool_name':'Bash','tool_input':{'command':'nl -ba policy.md'}})
            subprocess.run(['sh',str(hook)],input=event,text=True,capture_output=True,env=env,check=True)
            self.assertTrue(capture.is_file())

    def test_platform_bundles_include_binary_and_refuse_overwrite(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            binary = base / 'tokensaver-docs'
            binary.write_bytes(b'fixture')
            (base/'third-party').mkdir()
            (base/'third-party/pdfium-license.txt').write_text('upstream PDFium notices')
            output = base / 'plugins'
            command = [sys.executable, str(ROOT / 'scripts/package_plugins.py'), '--binary', str(binary), '--output', str(output)]
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            for platform in ('claude', 'codex', 'opencode'):
                self.assertEqual((output / platform / 'bin/tokensaver-docs').read_bytes(), b'fixture')
                self.assertIn('PDFium', (output/platform/'third-party/pdfium-license.txt').read_text())
            # The installed skill must advertise the user's actual conversion goal.
            for agent in ('claude', 'codex'):
                text = (output / agent / 'skills/tokensaver-docs/SKILL.md').read_text(encoding='utf-8')
                frontmatter = text.split('---', 2)[1]
                self.assertIn('description:', frontmatter)
                self.assertIn('Markdown', frontmatter)
                self.assertIn('HTML', frontmatter)
                self.assertIn('photo/image/screenshot', text)
                self.assertIn('output` is a directory', text)
                self.assertIn('ordinary image viewing or image questions', text)
                self.assertIn('For Codex, a same-session follow-up', text)
                self.assertIn('For OpenCode, continue a same-session document question', text)
                self.assertEqual(text, (ROOT/'plugins/skill/SKILL.md').read_text(encoding='utf-8'))
            opencode_skill=output/'opencode/skills/tokensaver-docs/SKILL.md'
            packaged_opencode_skill = opencode_skill.read_text(encoding='utf-8')
            self.assertEqual(
                packaged_opencode_skill,
                (ROOT/'plugins/opencode/skills/tokensaver-docs/SKILL.md').read_text(encoding='utf-8'),
            )
            self.assertIn('TokenSaver 서비스', packaged_opencode_skill)
            self.assertIn('same-session follow-up', packaged_opencode_skill)
            self.assertIn('Do not read the original file or attachment with generic filesystem/search tools as a fallback', packaged_opencode_skill)
            self.assertIn('skills',json.loads((output/'opencode/package.json').read_text())['files'])
            local_skill=(ROOT/'skills/tokensaver-docs/SKILL.md').read_text(encoding='utf-8').split('---',2)[1]
            self.assertIn('Markdown',local_skill)
            self.assertIn('HTML',local_skill)
            local_text=(ROOT/'skills/tokensaver-docs/SKILL.md').read_text(encoding='utf-8')
            self.assertIn('사진/이미지/스크린샷',local_text)
            self.assertIn('디렉터리다',local_text)
            claude = json.loads((output / 'claude/.mcp.json').read_text())
            codex = json.loads((output / 'codex/mcp.json').read_text())
            npm = json.loads((output / 'opencode/package.json').read_text())
            self.assertEqual(claude['mcpServers']['tokensaver-docs']['command'], '${CLAUDE_PLUGIN_ROOT}/bin/tokensaver-docs')
            self.assertEqual(claude['mcpServers']['tokensaver-docs']['args'], ['mcp'])
            self.assertEqual(codex['mcpServers']['tokensaver-docs']['type'], 'stdio')
            self.assertEqual(codex['mcpServers']['tokensaver-docs']['command'], 'sh')
            self.assertIn('/bin/' + binary.name, codex['mcpServers']['tokensaver-docs']['args'][-1])
            codex_root = output / 'codex'
            manifest = json.loads((codex_root / '.codex-plugin/plugin.json').read_text())
            interface = manifest['interface']
            self.assertEqual(manifest['name'], 'tokensaver-docs')
            self.assertEqual(interface['displayName'], 'TokenSaver Docs')
            self.assertEqual(interface['shortDescription'], 'Convert and reuse documents')
            icon = interface['logo'].removeprefix('./')
            self.assertEqual(interface['composerIcon'], interface['logo'])
            self.assertEqual((codex_root / icon).read_bytes(), (ROOT / 'assets/plugin/tokensaver-docs.svg').read_bytes())
            self.assertIn(icon, json.loads((codex_root / 'checksums.json').read_text()))
            self.assertEqual(npm['name'], 'tokensaver-docs-opencode')
            for agent, catalog_path in [('claude', '.claude-plugin/marketplace.json'), ('codex', '.agents/plugins/marketplace.json')]:
                catalog = json.loads((output/agent/catalog_path).read_text())
                self.assertEqual(catalog['name'], 'tokensaver-docs-marketplace')
                self.assertEqual(catalog['plugins'][0]['name'], 'tokensaver-docs')
                self.assertTrue((output/agent/'skills/tokensaver-docs/SKILL.md').is_file())
                hooks = json.loads((output/agent/'hooks/hooks.json').read_text())['hooks']
                self.assertEqual(list(hooks), ['UserPromptSubmit', 'PreToolUse'] if agent == 'codex' else ['UserPromptSubmit'])
                self.assertTrue(hooks['UserPromptSubmit'][0]['hooks'][0]['command'].endswith(' knowledge hook'))
            self.assertEqual(len(npm['os']), 1)
            self.assertEqual(len(npm['cpu']), 1)
            sentinel = output / 'sentinel'
            sentinel.write_text('keep')
            self.assertNotEqual(subprocess.run(command, capture_output=True).returncode, 0)
            self.assertEqual(sentinel.read_text(), 'keep')

    def test_codex_portable_command_keeps_windows_executable_name(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            binary = base / 'tokensaver-docs.exe'
            binary.write_bytes(b'fixture')
            (base/'third-party').mkdir()
            output = base / 'plugins'
            result = subprocess.run([sys.executable, str(ROOT / 'scripts/package_plugins.py'), '--binary', str(binary), '--output', str(output)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            codex = json.loads((output / 'codex/mcp.json').read_text())
            claude = json.loads((output / 'claude/.mcp.json').read_text())
            self.assertEqual(codex['mcpServers']['tokensaver-docs']['command'], 'powershell.exe')
            self.assertIn('/bin/tokensaver-docs.exe', codex['mcpServers']['tokensaver-docs']['args'][-1])
            self.assertEqual(claude['mcpServers']['tokensaver-docs']['command'], '${CLAUDE_PLUGIN_ROOT}/bin/tokensaver-docs.exe')
