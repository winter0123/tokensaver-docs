import base64
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from PIL import Image


@unittest.skipUnless(os.environ.get('TOKENSAVER_DOCS_PLUGIN'), 'built OpenCode plugin not supplied')
class OpenCodePluginTests(unittest.TestCase):
    def test_document_questions_use_attachments_and_previous_source(self):
        script = r"""
import assert from 'node:assert/strict';
import {pathToFileURL} from 'node:url';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
const {documentQuestionSources, pagedOpenCodeModels, markPendingImageAnalysis, updatePrepareSessionState, isImageAnalysisFollowUp, isCurrentConversationImageAnalysis, isImageModelSelectionTool, mustStopAfterCurrentConversationAnalysis, beginCurrentConversationImageAnalysis, currentConversationAnalysisStopResult, failCurrentConversationImageAnalysis} = await import(pathToFileURL(process.env.TOKENSAVER_DOCS_PLUGIN));
const pendingRequest={conversion:true,pending:false,completed:true};
assert.equal(markPendingImageAnalysis(pendingRequest,{image_analysis:'pending_authorized_model'}),true);
assert.equal(pendingRequest.pending,true,'image model selection must keep the conversion pending');
assert.equal(pendingRequest.completed,false,'pending model selection is not a completed conversion');
assert.equal(updatePrepareSessionState(pendingRequest,{status:'needs_review',image_analysis:'pending_authorized_model'}),true);
assert.equal(pendingRequest.pending,true,'needs_review with pending image analysis must remain resumable');
assert.equal(pendingRequest.completed,false,'model selection must not close the conversion session');
assert.equal(isImageAnalysisFollowUp(pendingRequest,'설명까지 다 넣어줘'),true,
  'the exact follow-up from the user must continue after needs_review');
assert.equal(isImageAnalysisFollowUp({...pendingRequest,pending:false},'설명까지 다 넣어줘'),false);
const completedRequest={conversion:true,pending:true,profile:{provider:'opencode',model:'x'}};
updatePrepareSessionState(completedRequest,{status:'ready'});
assert.equal(completedRequest.pending,false);
assert.equal(completedRequest.completed,true);
const analyzedRequest={conversion:true,profile:{provider:'openrouter',model:'vision'},uiMode:'analyze',
  uiModel:{provider:'openrouter',model:'vision'},uiRuntime:{runtime:'api'},
  uiConsent:{provider:'openrouter',model:'vision'},catalogModels:[{id:'vision'}],
  defaultConfirmation:{provider:'openrouter',model:'vision'},preferencesSaved:true};
const enteringRequest={conversion:true,uiMode:'analyze',completed:true,imageAnalysisResult:{files:[]}};
assert.equal(beginCurrentConversationImageAnalysis(enteringRequest),true);
assert.equal(enteringRequest.completed,false);
assert.equal(enteringRequest.imageAnalysisResult,undefined);
assert.equal(isCurrentConversationImageAnalysis({image_analysis:'## OCR\\nRecognized text'}),true);
assert.equal(isCurrentConversationImageAnalysis({image_analysis:'  '}),false);
assert.equal(updatePrepareSessionState(analyzedRequest,{
  status:'ready',image_analysis:'provided_by_active_conversation_model',
  files:[{source:'news.png',output:'/tmp/news.md',status:'완료',ai_calls:0}],total:1
}),true);
assert.equal(analyzedRequest.imageAnalysisMode,'current-conversation');
assert.equal(analyzedRequest.completed,true);
assert.equal(analyzedRequest.pending,false);
for (const key of ['profile','uiMode','uiModel','uiRuntime','uiConsent','catalogModels','defaultConfirmation','preferencesSaved'])
  assert.equal(analyzedRequest[key],undefined, 'current-model route must clear stale fallback state: '+key);
assert.equal(currentConversationAnalysisStopResult(analyzedRequest).status,'already_completed');
const failedRequest={conversion:true,profile:{provider:'openrouter',model:'vision'},uiMode:'analyze'};
assert.equal(failCurrentConversationImageAnalysis(failedRequest,'source image missing'),true);
assert.equal(failedRequest.imageAnalysisMode,'current-conversation');
assert.equal(failedRequest.imageAnalysisError,'source image missing');
assert.equal(failedRequest.pending,false);
assert.equal(failedRequest.completed,false);
assert.equal(failedRequest.profile,undefined);
assert.equal(currentConversationAnalysisStopResult(failedRequest).status,'analysis_failed');
const inProgressRequest={conversion:true,imageAnalysisMode:'current-conversation',completed:false};
assert.equal(currentConversationAnalysisStopResult(inProgressRequest).status,'analysis_in_progress');
assert.deepEqual(analyzedRequest.imageAnalysisResult.files,[{
  source:'news.png',output:'/tmp/news.md',status:'완료',ai_calls:0
}]);
assert.equal(mustStopAfterCurrentConversationAnalysis(analyzedRequest,'tokensaver_docs_list_image_models'),true);
assert.equal(mustStopAfterCurrentConversationAnalysis(analyzedRequest,'tokensaver_docs_setup_model'),true);
assert.equal(mustStopAfterCurrentConversationAnalysis(analyzedRequest,'tokensaver_docs_opencode_models'),true);
assert.equal(mustStopAfterCurrentConversationAnalysis(analyzedRequest,'tokensaver_docs_preferences',{set_mode:'analyze'}),true);
assert.equal(mustStopAfterCurrentConversationAnalysis(analyzedRequest,'tokensaver_docs_prepare'),true);
assert.equal(mustStopAfterCurrentConversationAnalysis(analyzedRequest,'tokensaver_docs_context'),false,
  'document context remains available after conversion');
assert.equal(isImageModelSelectionTool('tokensaver_docs_list_image_models'),true);
assert.equal(mustStopAfterCurrentConversationAnalysis({conversion:true},'tokensaver_docs_list_image_models'),false,
  'fallback selection remains available before current-model analysis');
const unrelatedRequest={conversion:false,pending:false};
assert.equal(markPendingImageAnalysis(unrelatedRequest,{image_analysis:'pending_authorized_model'}),false);
const opencodeModels = pagedOpenCodeModels({data:[
  {providerID:'opencode',id:'native-vision',capabilities:{input:['text','image']}},
  {providerID:'openrouter',id:'anthropic/claude-sonnet-vision',capabilities:{input:['text','image']}},
  {providerID:'openrouter',id:'openai/gpt-vision',capabilities:{input_modalities:['text','image']}},
  {providerID:'openrouter',id:'text-only',capabilities:{input:['text']}},
]});
assert.deepEqual(opencodeModels.models.map(model=>model.provider+'/'+model.id),[
  'opencode/native-vision',
  'openrouter/anthropic/claude-sonnet-vision',
  'openrouter/openai/gpt-vision'
]);
assert.equal(pagedOpenCodeModels([
  {providerID:'openrouter',id:'array-vision',inputModalities:['image']}
]).total,1);
const path = join(tmpdir(), '내 계약서.pdf');
const other = join(tmpdir(), 'other.pdf');
assert.deepEqual(documentQuestionSources('위약금은 얼마야?', [{url: pathToFileURL(path).href}]), [path]);
assert.deepEqual(documentQuestionSources('그럼 첫 달에는?', [], [path]), [path]);
assert.deepEqual(documentQuestionSources('오늘 할 일은?', [], [path]), []);
assert.deepEqual(documentQuestionSources('표지 수정해줘', [{path}]), []);
assert.deepEqual(documentQuestionSources('가격 비교해줘', [{path}, {path:other}]), [path, other]);
assert.deepEqual(documentQuestionSources('가격은?', [{url:'https://example.com/file.pdf'}]), []);
const {default: plugin} = await import(pathToFileURL(process.env.TOKENSAVER_DOCS_PLUGIN));
const session = new Map();
const tools = new Map();
let before;
await plugin.setup({
  mcp:{transform: async () => {}},
  skill:{transform: async () => {}},
  session:{hook:async (name, fn) => session.set(name, fn)},
  tool:{
    transform:async fn => fn({add: tool => tools.set(tool.name, tool)}),
    hook:async (name, fn) => {if (name === 'execute.before') before = fn;},
  },
});
assert.ok(tools.has('tokensaver_docs_capture_research'));
await before({tool:'tokensaver_docs_capture_research', sessionID:'new', input:{}});
await session.get('prompt')({sessionID:'new',messageID:'1',prompt:{text:'위약금은 얼마야?',files:[{path}]}});
const event = {sessionID:'new',system:[]};
await session.get('context')(event);
assert.match(event.system[0].text,/tokensaver_docs_context/);
assert.ok(event.system[0].text.includes(JSON.stringify([path])));
await assert.rejects(before({tool:'read',sessionID:'new',input:{filePath:path}}),/tokensaver_docs_context/);

"""
        result = subprocess.run(['node', '--input-type=module', '-e', script],
                                env=os.environ, capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_short_image_analysis_followup_keeps_conversion_session(self):
        script = r"""
import assert from 'node:assert/strict';
import {pathToFileURL} from 'node:url';
const {default: plugin} = await import(pathToFileURL(process.env.TOKENSAVER_DOCS_PLUGIN));
const hooks = new Map();
await plugin.setup({
  location:{directory:process.cwd()},
  session:{hook:async (name, fn) => hooks.set(name, fn)},
  skill:{transform:async () => {}},
  tool:{transform:async () => {},hook:async () => {}},
});
const sessionID='image-followup';
await hooks.get('prompt')({sessionID,messageID:'first',prompt:{
  text:'news.png 이미지 설명까지 포함해서 md파일로 변환해줘',
  files:[{path:'/tmp/news.png'}]
}});
const initial={sessionID,system:[]};
await hooks.get('context')(initial);
assert.ok(initial.system.some(item=>/inspect any standalone image visible in the active conversation model FIRST/.test(item.text)));
await hooks.get('prompt')({sessionID,messageID:'second',prompt:{
  text:'설명까지 다 넣어줘',
  files:[]
}});
const continued={sessionID,system:[]};
await hooks.get('context')(continued);
assert.ok(continued.system.some(item=>/inspect any standalone image visible in the active conversation model FIRST/.test(item.text)),
  'short image-analysis follow-up must retain the active conversion');
assert.ok(continued.system.some(item=>/inspect it directly with the current conversation model/.test(item.text)));
"""
        result = subprocess.run(['node', '--input-type=module', '-e', script],
                                env=os.environ, capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_inline_attachment_supplies_bounded_evidence_without_project_archive(self):
        script = r"""
import assert from 'node:assert/strict';
import {writeFile, readdir} from 'node:fs/promises';
import {pathToFileURL} from 'node:url';
import {join} from 'node:path';
const {default: plugin} = await import(pathToFileURL(process.env.TOKENSAVER_DOCS_PLUGIN));
const directory = process.cwd(), hooks = new Map();
await plugin.setup({
  location:{directory}, session:{hook:async (name, fn) => hooks.set(name, fn)},
  skill:{transform:async () => {}}, tool:{transform:async () => {},hook:async () => {}},
  mcp:{transform:async () => {}},
});
const source = '# Refund policy\nDeadline is seven days.\n\n# Inventory\n' + 'Stock count unchanged. '.repeat(1000);
await writeFile('policy.md', source);
const question = '환불 기한은 언제야?';
const wrapped = (body, text=question) => ({text:text + '\n\n<file name="policy.md">\n' + body + '\n</file>', files:[]});
const changed = wrapped('different contents');
await hooks.get('prompt')({sessionID:'test',messageID:'first',prompt:changed});
assert.ok(changed.text.includes('different contents'));
const prompt = wrapped(source);
await hooks.get('prompt')({sessionID:'test',messageID:'second',prompt});
assert.ok(prompt.text.includes('seven days'));
assert.ok(!prompt.text.includes('Stock count unchanged'));
assert.ok(prompt.text.length < source.length);
await assert.rejects(readdir(join(directory,'docs/tokensaver-docs')), {code:'ENOENT'});
const repeated = {text:'그럼 환불 기한은?',files:[]};
await hooks.get('prompt')({sessionID:'test',messageID:'third',prompt:repeated});
assert.ok(!repeated.text.includes('Local document evidence'), repeated.text);
const repeatedContext={sessionID:'test',system:[]};
await hooks.get('context')(repeatedContext);
assert.equal(repeatedContext.system.length,0);
await writeFile('policy.md', source.replace('seven days','eight days'));
const updated={text:'그럼 환불 기한은?',files:[]};
await hooks.get('prompt')({sessionID:'test',messageID:'fourth',prompt:updated});
assert.ok(updated.text.includes('Local document evidence'), updated.text);
assert.ok(updated.text.includes('eight days'));
assert.ok(!updated.text.includes('seven days'));
await writeFile('policy.md',source);
const exceptionSource='# Exceptions\nCustom orders are excluded.\n\n# Details\n'+'Unchanged detail. '.repeat(400);
await writeFile('exceptions.md',exceptionSource);
const compareQuestion='Compare the refund deadline with the exceptions.';
const compare={text:compareQuestion+'\n\n<file name="policy.md">\n'+source+'\n</file>\n\n<file name="exceptions.md">\n'+exceptionSource+'\n</file>',files:[]};
await hooks.get('prompt')({sessionID:'compare',messageID:'third',prompt:compare});
assert.ok(compare.text.includes('Local document evidence'), compare.text.slice(0, 1000));
assert.ok(compare.text.includes('policy.md'));
assert.ok(compare.text.includes('exceptions.md'));
assert.ok(!compare.text.includes('Unchanged detail.'));
assert.ok(compare.text.length < source.length + exceptionSource.length);
await assert.rejects(readdir(join(directory,'docs/tokensaver-docs')), {code:'ENOENT'});
const mismatch={text:compareQuestion+'\n\n<file name="policy.md">\n'+source+'\n</file>\n\n<file name="exceptions.md">\nstale content\n</file>',files:[]};
await hooks.get('prompt')({sessionID:'mismatch',messageID:'fourth',prompt:mismatch});
assert.ok(mismatch.text.includes('stale content'));
"""
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run(['node', '--input-type=module', '-e', script], cwd=tmp,
                                    capture_output=True, text=True, timeout=60)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_v2_bounded_project_source_resolution(self):
        script = r"""
import assert from 'node:assert/strict';
import {pathToFileURL} from 'node:url';
import {join} from 'node:path';
import {mkdtemp, mkdir, writeFile} from 'node:fs/promises';
import {tmpdir} from 'node:os';
const {resolveProjectSource} = await import(pathToFileURL(process.env.TOKENSAVER_DOCS_PLUGIN));
const root=await mkdtemp(join(tmpdir(),'tokensaver-source-'));
await mkdir(join(root,'하위 폴더'));
await writeFile(join(root,'하위 폴더','test.html'),'<p>ok</p>');
assert.deepEqual(await resolveProjectSource('test.html',root),
  {status:'ready',source:join(root,'하위 폴더','test.html')});
assert.equal((await resolveProjectSource(pathToFileURL(join(root,'하위 폴더','test.html')).href,root)).source,
  join(root,'하위 폴더','test.html'));
await writeFile(join(root,'하위 폴더','한글.html'.normalize('NFD')),'x');
const unicode=await resolveProjectSource('한글.html',root);
assert.equal(unicode.status,'ready');
assert.equal(unicode.source.normalize('NFC'),join(root,'하위 폴더','한글.html').normalize('NFC'));
await writeFile(join(root,'test.html'),'<p>direct</p>');
assert.equal((await resolveProjectSource('test.html',root)).source,join(root,'test.html'));
await writeFile(join(root,'하위 폴더','ambiguous.html'),'a');
await writeFile(join(root,'ambiguous.html'),'b');
await mkdir(join(root,'두번째 폴더'));
await writeFile(join(root,'두번째 폴더','ambiguous.html'),'c');
const ambiguous=await resolveProjectSource('ambiguous.html'.replace('ambiguous','same'),root);
assert.equal(ambiguous.status,'source_not_found');
await writeFile(join(root,'두번째 폴더','ambiguous.html'),'d');
const matched=await resolveProjectSource('ambiguous.html',root);
assert.equal(matched.source,join(root,'ambiguous.html'));
assert.equal((await resolveProjectSource('../outside.html',root)).status,'source_outside_project');
assert.equal((await resolveProjectSource('not-here.html',root)).status,'source_not_found');
console.log('PASS project path and Unicode source resolution');
"""
        env = dict(os.environ, TOKENSAVER_DOCS_PLUGIN=str(Path(os.environ['TOKENSAVER_DOCS_PLUGIN']).resolve()))
        result = subprocess.run(['node', '--input-type=module', '-e', script],
                                env=env, capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_v2_service_first_model_selection_and_one_time_approval(self):
        script = r"""
import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';
const {recordQuestionAnswers} = await import(pathToFileURL(process.env.TOKENSAVER_DOCS_PLUGIN));
const request={conversion:true,text:'Convert test.html to Markdown'};
const send=(title,options,selected,status='completed')=>recordQuestionAnswers({
  tool:'question',status,
  input:{questions:[{question:title,options:options.map(label=>({label}))}]},
  result:{output:{answers:[[selected]]}}
},request);
send('이미지를 Markdown에 어떻게 넣을까요?',
  ['이미지·글자·설명 넣기','이미지만 넣기'],'이미지·글자·설명 넣기');
assert.equal(request.uiMode,'analyze');
send('이미지 분석에 사용할 서비스(플랫폼)를 선택하세요.',
  ['Codex / GPT','Claude Code','OpenCode','API / OpenRouter','로컬 LLM'],'API / OpenRouter');
assert.deepEqual(request.uiRuntime,{runtime:'api',provider:'openrouter'});
request.catalogModels=[{provider:'openrouter',id:'anthropic/vision-test'}];
send('이미지 분석 모델을 선택하세요. 이번 변환에 한해 이미지가 외부 서비스로 전송됩니다.',
  ['anthropic/vision-test — image'],'anthropic/vision-test — image');
assert.deepEqual(request.uiModel,{provider:'openrouter',model:'anthropic/vision-test'});
assert.deepEqual(request.uiConsent,request.uiModel);
assert.equal(request.uiPersistentConsent,null);
const oneTime={conversion:true,uiMode:'analyze',
  uiModel:{provider:'openrouter',model:'anthropic/vision-test'}};
const oldSend=(selected,status='completed')=>recordQuestionAnswers({
  tool:'question',status,
  input:{questions:[{question:'OpenRouter anthropic/vision-test로 이미지 외부 전송을 허용할까요?',
    options:[{label:'이번에만 허용'},{label:'동의 안 함'}]}]},
  result:{output:{answers:[[selected]]}}
},oneTime);
oldSend('이번에만 허용');
assert.deepEqual(oneTime.uiConsent,oneTime.uiModel);
assert.equal(oneTime.uiPersistentConsent,undefined);
oneTime.uiConsent=null;
oldSend('이번에만 허용','error');
assert.equal(oneTime.uiConsent,null);
const alreadyConfigured={conversion:true,profile:{provider:'openrouter',model:'anthropic/vision-test'}};
recordQuestionAnswers({
  tool:'question',status:'completed',
  input:{questions:[{question:'이미지를 OpenRouter anthropic/vision-test 모델로 전송할까요?',
    options:[{label:'이번에만 허용'},{label:'동의 안 함'}]}]},
  result:{output:{answers:[['이번에만 허용']]}}
},alreadyConfigured);
assert.deepEqual(alreadyConfigured.uiConsent,alreadyConfigured.profile);
assert.equal(alreadyConfigured.uiPersistentConsent,undefined);
send('이미지를 Markdown에 어떻게 넣을까요?',
  ['이미지·글자·설명 넣기','이미지만 넣기'],'이미지·글자·설명 넣기');
send('이미지 분석에 사용할 서비스(플랫폼)를 선택하세요.',
  ['Codex / GPT','Claude Code','OpenCode','API / OpenRouter','로컬 LLM'],'로컬 LLM');
send('로컬 서버 제공자를 선택하세요.',
  ['Ollama','LM Studio','OpenAI 호환 서버'],'Ollama');
request.catalogModels=[{provider:'ollama',id:'llava:latest'}];
send('이미지 분석 모델을 선택하세요. 로컬 분석이므로 외부 전송 없음.',
  ['llava:latest'],'llava:latest');
assert.equal(request.uiRuntime.runtime,'local');
assert.equal(request.uiRuntime.provider,'ollama');
assert.equal(request.uiModel.provider,'local');
assert.equal(request.uiModel.model,'llava:latest');
assert.equal(request.uiPersistentConsent,null);
const openCode={conversion:true,uiMode:'analyze'};
const openSend=(question,options,selected)=>recordQuestionAnswers({
  tool:'question',status:'completed',
  input:{questions:[{question,options:options.map(label=>({label}))}]},
  result:{output:{answers:[[selected]]}}
},openCode);
openSend('이미지 분석에 사용할 서비스(플랫폼)를 먼저 선택하세요.',
  ['Codex / GPT','Claude Code','OpenCode','로컬 LLM'],'OpenCode');
openCode.catalogModels=[{provider:'deepseek',id:'deepseek-v4.1-flash-free'}];
openSend('이미지 분석 모델을 선택하세요. 선택한 외부 서비스로 이번 변환에 한해 이미지가 전송됩니다.',
  ['deepseek/deepseek-v4.1-flash-free'],'deepseek/deepseek-v4.1-flash-free');
assert.deepEqual(openCode.uiRuntime,{runtime:'opencode',provider:'deepseek'});
assert.deepEqual(openCode.uiModel,{provider:'opencode',model:'deepseek/deepseek-v4.1-flash-free'});
assert.deepEqual(openCode.uiConsent,openCode.uiModel);
assert.equal(openCode.uiPersistentConsent,undefined);
console.log('PASS form choices, catalog model and one-time authorization');
"""
        env = dict(os.environ, TOKENSAVER_DOCS_PLUGIN=str(Path(os.environ['TOKENSAVER_DOCS_PLUGIN']).resolve()))
        result = subprocess.run(['node', '--input-type=module', '-e', script],
                                env=env, capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_v2_question_form_answers_drive_choices_without_chat_reentry(self):
        # One completed OpenCode question tool result must be sufficient to
        # authorize a selected local mode. Image transfer needs an additional
        # explicit provider/model-specific answer, not the model selection alone.
        script = """
import { pathToFileURL } from 'node:url';
import assert from 'node:assert/strict';
const {recordQuestionAnswers} = await import(pathToFileURL(process.env.TOKENSAVER_DOCS_PLUGIN));
const request = {conversion:true, text:'Convert test.html to Markdown'};
const send = (question, option, answers, status='completed') => recordQuestionAnswers({
  tool:'question',status,
  input:{questions:[{question,options:option.map(label=>({label}))}]},
  result:{output:{answers:[[answers]]}}
},request);
send('test.html 안의 이미지를 Markdown에 어떻게 넣을까요?',
  ['이미지·글자·설명 넣기','이미지 링크만 넣기'], '이미지·글자·설명 넣기');
assert.equal(request.uiMode,'analyze');
assert.equal(request.uiConsent,null);
send('OpenRouter 이미지 분석 모델을 선택하세요 (외부 전송됩니다).',
  ['nvidia/nemotron-3.5-super-vl:free (Recommended)'],
  'nvidia/nemotron-3.5-super-vl:free (Recommended)');
assert.deepEqual(request.uiModel,{provider:'openrouter',model:'nvidia/nemotron-3.5-super-vl:free'});
assert.equal(request.uiConsent,null);
send('OpenRouter nvidia/nemotron-3.5-super-vl:free 모델로 이미지를 외부 전송하여 분석해도 될까요?',
  ['분석 동의','동의 안 함'],'분석 동의');
assert.deepEqual(request.uiConsent,request.uiModel);
send('OpenRouter nvidia/another:free 모델로 이미지를 외부 전송해도 될까요?',
  ['분석 동의','동의 안 함'],'분석 동의');
assert.deepEqual(request.uiConsent,request.uiModel);
send('test.html 안의 이미지를 Markdown에 어떻게 넣을까요?',
  ['이미지 링크만 넣기','이미지·글자·설명 넣기'],'이미지 링크만 넣기');
assert.equal(request.uiMode,'preserve');
assert.equal(request.uiConsent,null);
send('OpenRouter nvidia/nemotron-3.5-super-vl:free 모델로 이미지를 외부 전송해도 될까요?',
  ['분석 동의','동의 안 함'],'분석 동의','error');
assert.equal(request.uiConsent,null);
// A model-claimed answer not present in real form options cannot grant consent.
send('OpenRouter nvidia/nemotron-3.5-super-vl:free 모델로 이미지를 외부 전송해도 될까요?',
  ['동의 안 함'],'분석 동의');
assert.equal(request.uiConsent,null);
console.log('PASS: UI selection, explicit scoped consent, and deny-by-default');
"""
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run(
                ['node', '--input-type=module', '-e', script],
                env=dict(os.environ, XDG_CONFIG_HOME=tmp),
                capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_v2_registers_native_tools_without_mcp_and_read_hook(self):
        script = '''
import { pathToFileURL } from 'node:url';
import { readFile, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import assert from 'node:assert/strict';
const {default: plugin, TokenSaverDocsPlugin, insertImageAnalysisAfterReference} = await import(pathToFileURL(process.env.TOKENSAVER_DOCS_PLUGIN));
const legacy = await TokenSaverDocsPlugin();
const NL = String.fromCharCode(10);
const imageMarkdown = ['# Report', '', '![source](./photo.png)', '', 'Following paragraph.'].join(NL);
const insertedImageMarkdown = insertImageAnalysisAfterReference(imageMarkdown, ['## OCR', 'Recognized text'].join(NL));
assert.ok(insertedImageMarkdown.includes(['![source](./photo.png)', '', '## OCR', 'Recognized text', '', 'Following paragraph.'].join(NL)));

assert.throws(() => insertImageAnalysisAfterReference(['# Report', '', 'No image here.'].join(NL), 'OCR'), /Could not locate the source image reference/);

let mcpRegistrationCalls = 0, modelListCalls = 0, hook, contextHook, promptHook, skill;
const tools = new Map();
await plugin.setup({
  model:{list:async()=>{modelListCalls++;return []; }},
  // The OpenCode package must stay native-plugin-only even if a host exposes MCP APIs.
  mcp:{transform: async () => {mcpRegistrationCalls += 1;}},
  skill:{transform: async fn => fn({add: definition => {skill = definition}})},
  session:{hook: async (name, fn) => {if(name === 'prompt') promptHook = fn; else contextHook = fn}},
  tool:{transform:async fn=>fn({add(definition){tools.set(definition.name, definition)}}),hook: async (name, fn) => {hook = {name, fn}}},
});
const prepare = tools.get('tokensaver_docs_prepare');
assert.equal(prepare.description, legacy.tool.tokensaver_docs_prepare.description);
assert.match(prepare.description, /active conversation model/);
assert.match(prepare.description, /image_analysis/);
assert.match(prepare.description, /Do not select or invoke a separate model/);
assert.ok(prepare.input.properties.image_analysis, 'active-model image analysis is an explicit tool input');
const setupModel = tools.get('tokensaver_docs_setup_model');
assert.equal(setupModel.description, legacy.tool.tokensaver_docs_setup_model.description);
assert.match(setupModel.description, /If a question fails or is cancelled, stop and ask the user; never infer defer, model or confirmation arguments/);
const unapproved = await prepare.execute({source:'photo.png',image_mode:'analyze',model_provider:'openrouter',model:'nvidia/nemotron-3.5-super-vl:free'},{sessionID:'test'});
assert.equal(JSON.parse(unapproved.content).status, 'choice_required');
const inferredDefer = await setupModel.execute({defer:true},{sessionID:'test'});
assert.equal(JSON.parse(inferredDefer.content).status, 'choice_required');
assert.deepEqual(prepare.input.required, ['source']);
assert.deepEqual(prepare.input.properties.image_mode.enum, ['analyze', 'preserve', 'placeholder', 'save-path']);
assert.equal(skill.id, 'tokensaver-docs-opencode');
assert.equal(skill.name, 'TokenSaver Docs for OpenCode');
assert.match(skill.content, /tokensaver_docs_prepare/);
assert.equal(skill.path.replaceAll('\\\\', '/').split('/').at(-1), 'SKILL.md');
const conversion = {sessionID:'test',messages:[{info:{role:'user'},parts:[{type:'text',text:'photo.png 사진의 글자와 설명을 MD로 정리해줘'}]}],system:[],tools:{read:{},glob:{},shell:{},write:{},edit:{},tokensaver_docs_prepare:{},tokensaver_docs_read:{},tokensaver_docs_search:{},tokensaver_docs_convert:{},question:{}}};
await promptHook({sessionID:'test',messageID:'user-1',prompt:{text:'photo.png 사진의 글자와 설명을 MD로 정리해줘',files:[]}});
await contextHook(conversion);
assert.equal(conversion.system.length, 1);
assert.match(conversion.system[0].text, /inspect any standalone image visible in the active conversation model FIRST/);
assert.match(conversion.system[0].text, /Do not call tokensaver_docs_prepare, show a question, select a model, or invoke another model before this inspection/);
assert.match(conversion.system[0].text, /inspect it directly with the current conversation model/);
assert.match(conversion.system[0].text, /image_analysis argument/);
assert.match(skill.content, /BEFORE calling `tokensaver_docs_prepare`/);
assert.match(skill.content, /Do not show any model\/service selection question/);
assert.match(skill.content, /Only use the separate service\/model selector when the active conversation model explicitly cannot inspect/);
assert.match(conversion.system[0].text, /Only use the separate service\/model selector when the active conversation model explicitly cannot inspect the source image/);
assert.doesNotMatch(conversion.system[0].text, /never use untracked native chat vision/);

// Current-conversation analysis is a distinct execution route: it must ignore
// saved image profiles, bypass consent/model selection, preserve the PNG, and
// block every image-model catalog/setup tool after the analysis is inserted.
const currentSource=join(process.env.XDG_CONFIG_HOME,'news.png');
const currentOutput=join(process.env.XDG_CONFIG_HOME,'current-model-output');
await writeFile(currentSource,Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+j5WQAAAAASUVORK5CYII=','base64'));
await promptHook({sessionID:'active-model-analysis',prompt:{
  text:'Convert news.png to Markdown with image text and description.',
  files:[{type:'file',url:'file://'+currentSource,mime:'image/png'}]
}});
const currentModelResult=await prepare.execute({
  source:currentSource,output:currentOutput,image_mode:'analyze',
  image_analysis:'## OCR\\n\\nRecognized headline text.'
},{sessionID:'active-model-analysis',directory:process.env.XDG_CONFIG_HOME});
const currentPrepared=JSON.parse(currentModelResult.content);
assert.equal(currentPrepared.image_analysis,'provided_by_active_conversation_model');
assert.equal(currentPrepared.ai_calls,0);
assert.ok(currentPrepared.files?.[0]?.output);
const generatedMarkdown=await readFile(currentPrepared.files[0].output,'utf8');
assert.match(generatedMarkdown,/news\\.png/);
assert.match(generatedMarkdown,/Recognized headline text/);
const openCodeModels=tools.get('tokensaver_docs_opencode_models');
const afterAnalysis=JSON.parse((await openCodeModels.execute({}, {sessionID:'active-model-analysis'})).content);
assert.equal(afterAnalysis.status,'already_completed');
const afterCatalog=JSON.parse((await tools.get('tokensaver_docs_list_image_models').execute(
  {provider:'openrouter'},{sessionID:'active-model-analysis'})).content);
assert.equal(afterCatalog.status,'already_completed');
const afterSetup=JSON.parse((await setupModel.execute({}, {sessionID:'active-model-analysis'})).content);
assert.equal(afterSetup.status,'already_completed');
const afterPreferences=JSON.parse((await tools.get('tokensaver_docs_preferences').execute(
  {set_mode:'analyze'},{sessionID:'active-model-analysis'})).content);
assert.equal(afterPreferences.status,'already_completed');
const afterPrepare=JSON.parse((await prepare.execute(
  {source:currentSource,image_mode:'analyze'},{sessionID:'active-model-analysis'})).content);
assert.equal(afterPrepare.status,'already_completed');
const duplicateAnalysis=JSON.parse((await prepare.execute({
  source:currentSource,image_analysis:'## OCR\\nDuplicate analysis.'
},{sessionID:'active-model-analysis'})).content);
assert.equal(duplicateAnalysis.status,'already_completed',
  'a completed current-model analysis must be one-shot, even if a duplicate prepare includes image_analysis');
assert.equal(modelListCalls,0,'current-model analysis must never enumerate OpenCode models');
for (const mode of [{transcribe_images:true},{image_mode:'analyze'}]) {
  const retry = await prepare.execute({source:'photo.png',...mode},{sessionID:'test'});
  assert.equal(JSON.parse(retry.content).status, 'choice_required');
}
// OpenCode 2.5.1 may omit messageID from prompt-hook events. A real prompt
// still establishes a conversion request and must reach the normal current-model-first
// image workflow rather than being rejected as a missing user request.
await promptHook({sessionID:'missing-message-id',
  prompt:{text:'photo.png 사진의 글자와 설명을 MD로 정리해줘',files:[]}});
const missingIdContext={sessionID:'missing-message-id',messages:[],system:[]};
await contextHook(missingIdContext);
assert.match(missingIdContext.system[0].text,/inspect any standalone image visible in the active conversation model FIRST/);
const missingIdAnalyze=await prepare.execute(
  {source:'photo.png',image_mode:'analyze'},
  {sessionID:'missing-message-id'});
assert.equal(JSON.parse(missingIdAnalyze.content).status,'choice_required');
assert.doesNotMatch(missingIdAnalyze.content,/real image-to-Markdown request is required/);
const denial = {sessionID:'denial',messages:[{info:{role:'user'},parts:[{type:'text',text:'Convert photo.png text and description to MD. I do not approve image analysis with openrouter nvidia/nemotron-3.5-super-vl:free.'}]}],system:[]};
await promptHook({sessionID:'denial',messageID:'user-denial',prompt:{text:'Convert photo.png text and description to MD. I do not approve image analysis with openrouter nvidia/nemotron-3.5-super-vl:free.',files:[]}});
await contextHook(denial);
const deniedAnalyze = await prepare.execute({source:'photo.png',image_mode:'analyze',model_provider:'openrouter',model:'nvidia/nemotron-3.5-super-vl:free'},{sessionID:'denial'});
assert.equal(JSON.parse(deniedAnalyze.content).status, 'consent_declined');
await assert.rejects(hook.fn({tool:'read',sessionID:'test',input:{filePath:'photo.png'}}), /Use tokensaver_docs_prepare first/);
await assert.rejects(hook.fn({tool:'grep',sessionID:'test',input:{pattern:'image'}}), /Use tokensaver_docs_prepare first/);
const ordinary = {sessionID:'test',messages:[{info:{role:'user'},parts:[{type:'text',text:'What is in this photo?'}]}],system:[],tools:{read:{},glob:{},shell:{},tokensaver_docs_read:{}}};
await promptHook({sessionID:'test',messageID:'user-2',prompt:{text:'What is in this photo?',files:[]}});
await contextHook(ordinary);
assert.equal(ordinary.system.length, 0);
await hook.fn({tool:'read',sessionID:'test',input:{filePath:'photo.png'}});
await hook.fn({tool:'grep',sessionID:'test',input:{pattern:'image'}});
const alternative = {sessionID:'test',messages:[{info:{role:'user'},parts:[{type:'text',text:'Use Pandoc to convert photo.png to a Markdown file.'}]}],system:[],tools:{read:{},glob:{},shell:{},tokensaver_docs_read:{}}};
await promptHook({sessionID:'test',messageID:'user-3',prompt:{text:'Use Pandoc to convert photo.png to a Markdown file.',files:[]}});
await contextHook(alternative);
assert.equal(alternative.system.length, 0);
await hook.fn({tool:'read',sessionID:'test',input:{filePath:'photo.png'}});
const reset = {sessionID:'test',messages:[...conversion.messages,{info:{role:'assistant'},parts:[]},{info:{role:'user'},parts:[{type:'text',text:'What is in this photo?'}]}],system:[]};
await promptHook({sessionID:'test',messageID:'user-4',prompt:{text:'What is in this photo?',files:[]}});
await contextHook(reset);
assert.equal(reset.system.length, 0);
assert.equal(mcpRegistrationCalls, 0, 'plugin must not register an internal MCP server');
assert.ok(tools.has('tokensaver_docs_prepare'));
assert.ok(tools.has('tokensaver_docs_context'));
assert.equal(hook.name, 'execute.before');
const evidence = tools.get('tokensaver_docs_context');
assert.deepEqual(evidence.input.required, ['source','query']);
assert.equal(evidence.input.properties.use_configured_providers, undefined);
await hook.fn({tool:evidence.name, sessionID:'evidence', input:{}});
assert.equal(tools.has('tokensaver-docs_context_documents'), false,
  'the MCP compatibility alias must not be registered by the native plugin');
const evidenceFile = join(process.env.XDG_CONFIG_HOME, 'policy.md');
await writeFile(evidenceFile, '# Policy\\nRefunds are allowed for seven days.\\nCustom orders are excluded.\\n');
const evidenceArgs = {source:evidenceFile, query:'Refunds', max_tokens:300};
const evidenceResult = JSON.parse((await evidence.execute(evidenceArgs, {sessionID:'evidence'})).content);
assert.equal(evidenceResult.excerpts[0].start_line, 1);
assert.match(evidenceResult.excerpts[0].text, /Custom orders are excluded/);
assert.ok(evidenceResult.excerpts[0].text.startsWith('[L1] '));
const legacyEvidence = JSON.parse(await legacy.tool.tokensaver_docs_context.execute(evidenceArgs));
assert.deepEqual({...evidenceResult,excerpts:evidenceResult.excerpts.map(excerpt => ({...excerpt,
  text:excerpt.text.split(String.fromCharCode(10)).map(line => line.startsWith('[L') ? line.slice(line.indexOf('] ')+2) : line).join(String.fromCharCode(10))}))}, legacyEvidence);
await hook.fn({tool: 'other', input: {}});
'''
        with tempfile.TemporaryDirectory() as tmp:
            # The frozen Windows executable may take longer than 30 seconds
            # to start on a loaded CI runner (antivirus/first-run extraction).
            # A real tool failure still returns non-zero and fails this test.
            result = subprocess.run(['node', '--input-type=module', '-e', script], env=dict(os.environ, XDG_CONFIG_HOME=tmp), capture_output=True, text=True, timeout=120)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_embedded_image_read_waits_for_choice_without_writing_beside_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            image = root / 'image.png'
            Image.new('RGB', (10, 12), 'blue').save(image)
            source_dir = root / 'read-only'
            source_dir.mkdir()
            payload = base64.b64encode(image.read_bytes()).decode()
            for name, prefix in [('lower.html', 'data:image/png;base64,'), ('upper.html', 'DATA:IMAGE/PNG;BASE64,')]:
                (source_dir / name).write_text('<p>Refunds within seven days.</p><img src="' + prefix + payload + '">')
            html = '<p>Refunds within seven days.</p><img src="data:image/png;base64,' + payload + '">'
            (source_dir / 'utf16le.html').write_bytes(b'\xff\xfe' + html.encode('utf-16-le'))
            (source_dir / 'utf16be.html').write_bytes(b'\xfe\xff' + html.encode('utf-16-be'))
            source_dir.chmod(0o555)
            script = '''
import { readFile } from 'node:fs/promises';
import { pathToFileURL } from 'node:url';
import { join, relative } from 'node:path';
import assert from 'node:assert/strict';
const {TokenSaverDocsPlugin} = await import(pathToFileURL(process.env.TOKENSAVER_DOCS_PLUGIN));
const plugin = await TokenSaverDocsPlugin();
for (const name of ['utf16be.html', 'utf16le.html', 'upper.html', 'lower.html']) {
  const source = join(process.env.TEST_SOURCE_DIR, name);
  const call = {args: {filePath: source}};
  await plugin['tool.execute.before']({tool: 'read'}, call);
  assert.notEqual(call.args.filePath, source);
  assert.equal(call.args.limit, 40);
  const prepared = JSON.parse(await plugin.tool.tokensaver_docs_prepare.execute({source, output: join(process.env.TEST_OUTPUT, name), image_mode: 'preserve'}));
  const output = prepared.files[0].output;
  assert.ok(relative(process.env.TEST_SOURCE_DIR, output).startsWith('..'));
  assert.ok((await readFile(output, 'utf8')).includes('seven days'));
  assert.equal(prepared.ai_calls, 0);
}
'''
            env = dict(os.environ, TOKENSAVER_DOCS_PLUGIN=str(Path(os.environ['TOKENSAVER_DOCS_PLUGIN']).resolve()),
                       TEST_SOURCE_DIR=str(source_dir), TEST_OUTPUT=str(root/'out'), XDG_CONFIG_HOME=str(root/'config'), TOKENSAVER_DOCS_CACHE_DIR=str(root/'cache'))
            try:
                result = subprocess.run(['node', '--input-type=module', '-e', script], env=env,
                                        capture_output=True, text=True, timeout=120)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            finally:
                source_dir.chmod(0o755)

    def test_raw_embedded_html_read_requires_explicit_preparation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            image=root/'image.png';Image.new('RGB',(10,12),'blue').save(image)
            source=root/'policy.html'
            source.write_text('<p>Refunds within seven days.</p><img alt="Refund policy" src="data:image/png;base64,'+base64.b64encode(image.read_bytes()).decode()+'">')
            script='''
import { readFile } from 'node:fs/promises';
import { pathToFileURL } from 'node:url';
import assert from 'node:assert/strict';
const {TokenSaverDocsPlugin}=await import(pathToFileURL(process.env.TOKENSAVER_DOCS_PLUGIN));
const plugin=await TokenSaverDocsPlugin();
const call={args:{filePath:process.env.TEST_HTML,offset:1000,limit:2000}};
await plugin['tool.execute.before']({tool:'read'},call);
assert.notEqual(call.args.filePath,process.env.TEST_HTML);
assert.equal(call.args.offset, 0);
assert.equal(call.args.limit, 40);
const result=JSON.parse(await plugin.tool.tokensaver_docs_prepare.execute({source:process.env.TEST_HTML,output:process.env.TEST_OUTPUT,image_mode:'placeholder'}));
const text=await readFile(result.files[0].output,'utf8');
assert.ok(text.includes('seven days'));
assert.ok(text.includes('[이미지]'));
assert.ok(!text.includes('data:image'));
assert.ok(!text.includes('!['));
assert.equal(result.total,1);
assert.equal(result.files[0].ai_calls,0);
console.log('PASS: native read asks and explicit placeholder preparation preserves text');
'''
            env=dict(os.environ,TOKENSAVER_DOCS_PLUGIN=str(Path(os.environ['TOKENSAVER_DOCS_PLUGIN']).resolve()),TEST_HTML=str(source),TEST_OUTPUT=str(root/'out'),XDG_CONFIG_HOME=str(root/'config'),TOKENSAVER_DOCS_CACHE_DIR=str(root/'cache'))
            result=subprocess.run(['node','--input-type=module','-e',script],env=env,capture_output=True,text=True,timeout=120)
            self.assertEqual(result.returncode,0,result.stdout+result.stderr)


    def test_pending_image_analysis_forces_searchable_opencode_model_picker(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            tui_path = root / "tui.js"
            source_tui = Path(__file__).resolve().parents[1] / "plugins/opencode/tui.js"
            tui_path.write_text(source_tui.read_text(encoding="utf-8"), encoding="utf-8")
            (root / "package.json").write_text('{"type":"module"}', encoding="utf-8")
            stub = root / "node_modules" / "@opencode" / "plugin"
            stub.mkdir(parents=True)
            (stub / "package.json").write_text(
                '{"type":"module","exports":{"./tui":"./tui.js"}}', encoding="utf-8")
            (stub / "tui.js").write_text("export const Plugin={define: value => value};", encoding="utf-8")
            script = r"""
import assert from 'node:assert/strict';
import {pathToFileURL} from 'node:url';
const pluginURL = pathToFileURL(process.env.TOKENSAVER_DOCS_PLUGIN);
const {markPendingImageAnalysis, normalizeImageWizardQuestion, recordQuestionAnswers} = await import(pluginURL);
const request = {conversion:true};
assert.equal(markPendingImageAnalysis(request, {image_analysis:'pending_authorized_model'}), true);
assert.equal(request.uiMode, 'analyze');
const generic = {questions:[{header:'',question:'이미지 분석 모델을 선택하세요.',
  options:[{label:'Claude sonnet (Recommended)'},{label:'Claude opus'},{label:'Codex gpt-6.3-astra'}]}]};
const serviceForm = normalizeImageWizardQuestion(generic, request);
assert.equal(serviceForm.questions[0].header, 'TokenSaver 서비스');
assert.ok(serviceForm.questions[0].options.some(option => option.label === 'OpenCode'));
recordQuestionAnswers({tool:'question',status:'completed',input:serviceForm,
  result:{output:{answers:[['OpenCode']]}}}, request);
assert.deepEqual(request.uiRuntime, {runtime:'opencode'});
request.catalogModels = [{provider:'openai',id:'gpt-6.3-astra',name:'GPT 6.3 Astra',vision:'supported'}];
const modelForm = normalizeImageWizardQuestion({questions:[{
  header:'TokenSaver 모델',question:'이미지 분석 모델을 선택하세요.',
  options:[{label:'Claude sonnet'},{label:'Claude opus'},{label:'Codex gpt-6.3-astra'}]
}]}, request);
assert.deepEqual(modelForm.questions[0].options.map(option => option.label), ['openai/gpt-6.3-astra']);
const {tokensaverModelForm, searchTokensaverModels} = await import(pathToFileURL(process.env.TOKENSAVER_DOCS_TUI));
const detected = tokensaverModelForm({title:'TokenSaver 모델',fields:[
  {key:'metadata',type:'string'},
  {key:'model',type:'string',options:modelForm.questions[0].options}
]});
assert.ok(detected);
assert.equal(detected.fieldKey, 'model');
assert.equal(searchTokensaverModels('gpt 6.3', detected.options).length, 1);
assert.equal(searchTokensaverModels('claude', detected.options).length, 0);
console.log('PASS: pending image flow forces OpenCode live catalog and searchable TUI picker');
"""
            env = dict(os.environ,
                       TOKENSAVER_DOCS_PLUGIN=str(Path(os.environ['TOKENSAVER_DOCS_PLUGIN']).resolve()),
                       TOKENSAVER_DOCS_TUI=str(tui_path))
            result = subprocess.run(['node', '--input-type=module', '-e', script],
                                    env=env, cwd=root, capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
