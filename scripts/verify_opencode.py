# SPDX-License-Identifier: MIT
# Copyright (c) 2026 winter0123 and tokensaver-docs contributors
"""Run an isolated real-host check; never count CLI fallback as MCP success."""
import argparse,json,os,re,shutil,subprocess,tempfile
from pathlib import Path


def inspect_events(path):
    calls=[]
    for line in Path(path).read_text().splitlines():
        event=json.loads(line)  # Damaged or combined logs must fail verification.
        if not isinstance(event,dict):
            raise ValueError('Malformed host event')
        if event.get('type')!='tool_use':continue
        part=event.get('part')
        if not isinstance(part,dict) or not isinstance(part.get('tool'),str):
            raise ValueError('Malformed host tool event')
        tool=part['tool']
        if tool not in ('tokensaver-docs_prepare_documents','tokensaver_docs_prepare'):
            if tool in ('shell','execute','bash','read','glob','grep','webfetch'):
                raise ValueError('Host used a CLI/code fallback')
            raise ValueError('Host used an unexpected tool or MCP fallback')
        state=part.get('state')
        if not isinstance(state,dict) or state.get('status')!='completed':
            raise ValueError('Preparation tool did not complete')
        try:
            result=json.loads(state['output'])
        except (KeyError,TypeError,json.JSONDecodeError) as exc:
            raise ValueError('Preparation tool returned invalid JSON') from exc
        if not isinstance(result,dict) or not isinstance(result.get('status'),str):
            raise ValueError('Preparation tool returned an invalid result')
        ai_calls=result.get('ai_calls')
        if isinstance(ai_calls,bool) or not isinstance(ai_calls,int) or ai_calls<0:
            raise ValueError('Preparation tool returned an invalid AI-call count')
        calls.append({'tool':tool,'status':result['status'],'ai_calls':ai_calls})
    return calls


def build_public_report(model, version, exit_code, calls):
    return {
        'model': model,
        'version': version,
        'exit_code': exit_code,
        'calls': calls,
        'passed': exit_code == 0 and len(calls) == 2
        and [call['status'] for call in calls] == ['ready', 'ready']
        and [call['ai_calls'] for call in calls] == [5, 0],
    }


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--plugin',required=True,type=Path)
    parser.add_argument('--env-file',required=True,type=Path)
    args=parser.parse_args()
    repo=Path(__file__).resolve().parents[1]
    from tokensaver_docs.providers import list_models,eligible
    model='nvidia/nemotron-3.5-super-vl:free'
    if not any(m['id']==model and eligible(m,'image') and eligible(m,'text') for m in list_models()):
        raise ValueError('Free model/input support not verified')
    key=None
    for line in args.env_file.read_text().splitlines():
        match=re.fullmatch(r'\s*(?:export\s+)?OPENROUTER_API_KEY\s*=\s*(.*?)\s*',line)
        if match:key=match[1].strip('"\'')
    if not key:raise ValueError('API key missing')
    root=Path(tempfile.mkdtemp(prefix='tokensaver-docs-host-')).resolve()
    plugins=root/'.opencode/plugins';plugins.mkdir(parents=True)
    (plugins/'tokensaver-docs.js').write_text('export {default} from '+json.dumps(args.plugin.resolve().as_uri())+';\n')
    (root/'opencode.json').write_text(json.dumps({'share':'disabled','permissions':[{'action':name,'resource':'*','effect':'deny'} for name in ('shell','execute','bash','read','glob','grep','write','edit')]}))
    for path in (repo/'benchmarks/image-eval/fixtures').iterdir():
        if path.is_file():shutil.copy2(path,root/path.name)
    env=dict(os.environ,PWD=str(root),OPENROUTER_API_KEY=key,XDG_CONFIG_HOME=str(root/'config'),TOKENSAVER_DOCS_CACHE_DIR=str(root/'cache'))
    version=subprocess.check_output(['opencode','--version'],text=True).strip()
    run_info={'directory':str(root),'plugin':str(args.plugin.resolve()),'model':model,'version':version}
    (root/'run.json').write_text(json.dumps(run_info,indent=2))
    print('Evidence:',root,flush=True)
    prompt=f'''Use the available tokensaver-docs document preparation tool, with source={root/'examples.html'}, output={root/'output'}, image_mode=analyze, model_provider=openrouter, model={model}. User explicitly approves image analysis of these synthetic fixtures and one-time model use; do not save defaults. Use the actual tool schema from your available tool list, not a guessed name. Do not read source files or run code or shell. Once preparation succeeds, call the same tool again with identical arguments. Report both ai_calls values. Stop and report a tool error instead of using a CLI fallback.'''
    with (root/'events.jsonl').open('x') as out,(root/'stderr.log').open('x') as err:
        result=subprocess.run(['opencode','run','--standalone','--auto','--model','openrouter/'+model,'--format','json',prompt],cwd=root,env=env,stdout=out,stderr=err,timeout=600)
    calls=inspect_events(root/'events.jsonl')
    report=build_public_report(model,version,result.returncode,calls)
    (root/'result.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print(json.dumps(report,ensure_ascii=False))
    if not report['passed']:raise SystemExit(1)


if __name__=='__main__':main()
