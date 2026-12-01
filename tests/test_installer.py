import hashlib,json,tempfile,unittest
from pathlib import Path
from tokensaver_docs.installer import install_bundle,verify_bundle

class InstallerTests(unittest.TestCase):
    def make_claude_bundle(self, root):
        import os, platform, sys
        from tokensaver_docs import __version__
        bundle=root/'bundle'
        (bundle/'bin').mkdir(parents=True)
        exe='tokensaver-docs.exe' if os.name=='nt' else 'tokensaver-docs'
        (bundle/'bin'/exe).write_bytes(b'executable')
        (bundle/'.claude-plugin').mkdir()
        (bundle/'.claude-plugin/marketplace.json').write_text(json.dumps({'plugins':[{'name':'tokensaver-docs','source':'./'}]}))
        cpu={'amd64':'x64','x86_64':'x64','aarch64':'arm64','arm64':'arm64'}[platform.machine().lower()]
        (bundle/'platform.json').write_text(json.dumps({'os':sys.platform,'cpu':cpu,'agent':'claude','version':__version__}))
        checks={p.relative_to(bundle).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in bundle.rglob('*') if p.is_file()}
        (bundle/'checksums.json').write_text(json.dumps(checks))
        return bundle

    def make_codex_bundle(self, root):
        import os, platform, sys
        from tokensaver_docs import __version__
        bundle=root/'codex-bundle'
        (bundle/'bin').mkdir(parents=True)
        exe='tokensaver-docs.exe' if os.name=='nt' else 'tokensaver-docs'
        (bundle/'bin'/exe).write_bytes(b'executable')
        catalog=bundle/'.agents/plugins/marketplace.json'
        catalog.parent.mkdir(parents=True)
        catalog.write_text(json.dumps({
            'name':'tokensaver-docs-marketplace',
            'plugins':[{
                'name':'tokensaver-docs',
                'source':{'source':'local','path':'./'},
                'policy':{'installation':'AVAILABLE','authentication':'ON_INSTALL'},
                'category':'Productivity'
            }]
        }))
        cpu={'amd64':'x64','x86_64':'x64','aarch64':'arm64','arm64':'arm64'}[platform.machine().lower()]
        (bundle/'platform.json').write_text(json.dumps({
            'os':sys.platform,'cpu':cpu,'agent':'codex','version':__version__
        }))
        checks={p.relative_to(bundle).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()
                for p in bundle.rglob('*') if p.is_file()}
        (bundle/'checksums.json').write_text(json.dumps(checks))
        return bundle

    def test_requested_version_mismatch_does_not_install(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);bundle=self.make_claude_bundle(root)
            with self.assertRaisesRegex(ValueError,'버전'):
                install_bundle(bundle,'claude',destination=root/'installed',expected_version='9.9.9')
            self.assertFalse((root/'installed').exists())

    def test_registration_failure_restores_previous_catalog(self):
        from unittest.mock import patch
        import subprocess
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);bundle=self.make_claude_bundle(root)
            catalog=root/'installed/marketplace/.claude-plugin/marketplace.json'
            valid_previous = json.dumps({'plugins':[{'name':'user-plugin','source':'./plugins/user'}]})
            for old in (None, valid_previous):
                if old is not None:
                    catalog.parent.mkdir(parents=True,exist_ok=True)
                    catalog.write_text(old)
                with patch('tokensaver_docs.installer.subprocess.run',side_effect=subprocess.CalledProcessError(1,'claude')):
                    with self.assertRaises(subprocess.CalledProcessError):
                        install_bundle(bundle,'claude',destination=root/'installed')
                if old is None:self.assertFalse(catalog.exists())
                else:self.assertEqual(catalog.read_text(),old)

    def test_codex_registration_merges_existing_catalog_and_is_idempotent(self):
        from unittest.mock import patch
        import subprocess
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);bundle=self.make_codex_bundle(root);destination=root/'installed'
            catalog=destination/'marketplace/.agents/plugins/marketplace.json'
            catalog.parent.mkdir(parents=True)
            existing={
                'name':'tokensaver-docs-marketplace',
                'description':'user marketplace metadata',
                'owner':{'name':'local owner'},
                'plugins':[
                    {'name':'other-plugin','source':{'source':'local','path':'./plugins/other'}},
                    {'name':'tokensaver-docs','source':{'source':'local','path':'./plugins/old'},
                     'policy':{'installation':'DISABLED'},'user_note':'keep this'}
                ]
            }
            original=json.dumps(existing)
            catalog.write_text(original,encoding='utf-8')
            completed=subprocess.CompletedProcess([],0,'','')
            with patch('tokensaver_docs.installer.subprocess.run',return_value=completed) as run:
                first=install_bundle(bundle,'codex',destination=destination)
                once=json.loads(catalog.read_text(encoding='utf-8'))
                self.assertEqual(once['description'],'user marketplace metadata')
                self.assertEqual(once['owner'],{'name':'local owner'})
                self.assertIn('other-plugin',[item['name'] for item in once['plugins']])
                entries=[item for item in once['plugins'] if item['name']=='tokensaver-docs']
                self.assertEqual(len(entries),1)
                self.assertEqual(entries[0]['source'],{'source':'local','path':'./plugins/'+first.name})
                self.assertEqual(entries[0]['policy'],{'installation':'DISABLED'})
                self.assertEqual(entries[0]['user_note'],'keep this')

                second=install_bundle(bundle,'codex',destination=destination)
                twice=json.loads(catalog.read_text(encoding='utf-8'))
                self.assertEqual(second,first)
                self.assertEqual(twice,once)
                self.assertEqual(run.call_count,4)
                self.assertEqual(run.call_args_list[0].args[0][:4],
                                 ['codex','plugin','marketplace','add'])
                self.assertEqual(run.call_args_list[1].args[0],
                                 ['codex','plugin','add','tokensaver-docs@tokensaver-docs-marketplace'])

    def test_codex_registration_failure_restores_previous_catalog(self):
        from unittest.mock import patch
        import subprocess
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);bundle=self.make_codex_bundle(root);destination=root/'installed'
            catalog=destination/'marketplace/.agents/plugins/marketplace.json'
            catalog.parent.mkdir(parents=True)
            original=json.dumps({
                'name':'tokensaver-docs-marketplace',
                'plugins':[{'name':'other-plugin','source':{'source':'local','path':'./plugins/other'}}]
            })
            catalog.write_text(original,encoding='utf-8')
            with patch('tokensaver_docs.installer.subprocess.run',
                       side_effect=subprocess.CalledProcessError(1,['codex','plugin'])):
                with self.assertRaises(subprocess.CalledProcessError):
                    install_bundle(bundle,'codex',destination=destination)
            self.assertEqual(catalog.read_text(encoding='utf-8'),original)

    def test_codex_plugin_install_failure_restores_catalog_after_marketplace_add(self):
        from unittest.mock import patch
        import subprocess
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);bundle=self.make_codex_bundle(root);destination=root/'installed'
            catalog=destination/'marketplace/.agents/plugins/marketplace.json'
            catalog.parent.mkdir(parents=True)
            original=json.dumps({
                'name':'tokensaver-docs-marketplace',
                'description':'keep marketplace metadata',
                'plugins':[{'name':'other-plugin','source':{'source':'local','path':'./plugins/other'}}]
            })
            catalog.write_text(original,encoding='utf-8')
            completed=subprocess.CompletedProcess([],0,'','')
            failure=subprocess.CalledProcessError(1,['codex','plugin','add'])
            with patch('tokensaver_docs.installer.subprocess.run',
                       side_effect=[completed,failure]) as run:
                with self.assertRaises(subprocess.CalledProcessError):
                    install_bundle(bundle,'codex',destination=destination)
            self.assertEqual(run.call_count,2)
            self.assertEqual(run.call_args_list[0].args[0][:4],
                             ['codex','plugin','marketplace','add'])
            self.assertEqual(run.call_args_list[1].args[0],
                             ['codex','plugin','add','tokensaver-docs@tokensaver-docs-marketplace'])
            self.assertEqual(catalog.read_text(encoding='utf-8'),original)

    def test_codex_registration_refuses_unrelated_marketplace_catalog(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);bundle=self.make_codex_bundle(root);destination=root/'installed'
            catalog=destination/'marketplace/.agents/plugins/marketplace.json'
            catalog.parent.mkdir(parents=True)
            original='{"name":"user-owned-marketplace","plugins":[]}'
            catalog.write_text(original,encoding='utf-8')
            with patch('tokensaver_docs.installer.subprocess.run') as run:
                with self.assertRaisesRegex(ValueError,'안전하게 갱신'):
                    install_bundle(bundle,'codex',destination=destination)
            self.assertEqual(catalog.read_text(encoding='utf-8'),original)
            run.assert_not_called()

    def test_integrity_idempotency_and_user_plugin_preservation(self):
        import os
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);bundle=root/'bundle';(bundle/'bin').mkdir(parents=True)
            exe='tokensaver-docs.exe' if os.name=='nt' else 'tokensaver-docs'
            (bundle/'bin'/exe).write_bytes(b'executable')
            (bundle/'index.js').write_text('export const TokenSaverDocsPlugin=()=>({});')
            (bundle/'package.json').write_text('{}')
            (bundle/'skills/tokensaver-docs').mkdir(parents=True)
            (bundle/'skills/tokensaver-docs/SKILL.md').write_text('---\nname: tokensaver-docs\ndescription: Convert files to Markdown.\n---\n')
            import platform,sys
            cpu={'amd64':'x64','x86_64':'x64','aarch64':'arm64','arm64':'arm64'}[platform.machine().lower()]
            from tokensaver_docs import __version__
            (bundle/'platform.json').write_text(json.dumps({'os':sys.platform,'cpu':cpu,'agent':'opencode','version':__version__}))
            checks={p.relative_to(bundle).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in bundle.rglob('*') if p.is_file()}
            (bundle/'checksums.json').write_text(json.dumps(checks))
            args=dict(destination=root/'installed',config_dir=root/'config')
            from unittest.mock import patch
            import subprocess
            for major, expected in [('1', 'TokenSaverDocsPlugin'), ('2', 'default')]:
                with patch('tokensaver_docs.installer.shutil.which', return_value='/usr/bin/opencode'), patch('tokensaver_docs.installer.subprocess.run', return_value=subprocess.CompletedProcess([], 0, f'opencode v{major}.1.3', '')):
                    first=install_bundle(bundle,'opencode',**args)
                    self.assertEqual(install_bundle(bundle,'opencode',**args),first)
                    self.assertIn('export { '+expected+' }', (root/'config/plugins/tokensaver-docs.js').read_text())
                    self.assertEqual((first/'skills/tokensaver-docs/SKILL.md').read_text(), (bundle/'skills/tokensaver-docs/SKILL.md').read_text())
            shim=root/'config/plugins/tokensaver-docs.js';shim.write_text('// user plugin')
            with self.assertRaises(ValueError):install_bundle(bundle,'opencode',**args)
            self.assertEqual(shim.read_text(),'// user plugin')
            (bundle/'index.js').write_text('tampered')
            with self.assertRaises(ValueError):verify_bundle(bundle)
