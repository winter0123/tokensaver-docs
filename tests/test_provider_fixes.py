import json,os,shutil,subprocess,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from PIL import Image,ImageDraw,ImageFont
from tokensaver_docs.providers import generate

class ProviderFixTests(unittest.TestCase):
 def test_image_rejection_explains_capability_and_price_separately(self):
  from tokensaver_docs.providers import ConversionError
  cases=[
   ({'input_modalities':['text']}, {'prompt':'0','completion':'0'}, '이미지 입력을 지원하지'),
   ({'input_modalities':['image']}, {'prompt':'0.1','completion':'0'}, '무료가 아니'),
   ({'input_modalities':['image']}, {}, '무료 가격을 확인'),
   ({}, {'prompt':'0','completion':'0'}, '입력 지원 여부를 확인'),
  ]
  with tempfile.TemporaryDirectory() as folder:
   path=Path(folder)/'sample.png';path.write_bytes(b'image')
   for architecture,pricing,message in cases:
    model={'id':'chosen','architecture':architecture,'pricing':pricing}
    with self.subTest(message=message),patch.dict('os.environ',{'OPENROUTER_API_KEY':'test'}),patch('tokensaver_docs.providers.list_models',return_value=[model]),patch('tokensaver_docs.providers.request_json') as request:
     with self.assertRaisesRegex(ConversionError,message):
      generate(path,'image',{'provider':'openrouter','model':'chosen'})
     request.assert_not_called()

 def test_payment_rejection_is_not_reported_as_format_failure(self):
  from urllib.error import HTTPError
  from tokensaver_docs.providers import request_json,ConversionError
  with patch('tokensaver_docs.providers.urllib.request.urlopen',side_effect=HTTPError('https://example.invalid',402,'private',{},None)):
   with self.assertRaisesRegex(ConversionError,'잔액·결제'):
    request_json('https://example.invalid')

 def test_audio_uses_chat_audio_input(self):
  with tempfile.TemporaryDirectory() as folder:
   path=Path(folder)/'sample.wav';path.write_bytes(b'RIFF')
   model={'id':'audio:free','pricing':{'prompt':'0','completion':'0'},'architecture':{'input_modalities':['audio']}}
   response={'choices':[{'finish_reason':'stop','message':{'content':'테스트 음성'}}]}
   with patch.dict('os.environ',{'OPENROUTER_API_KEY':'test'}),patch('tokensaver_docs.providers.list_models',return_value=[model]),patch('tokensaver_docs.providers.request_json',return_value=response) as request:
    self.assertEqual(generate(path,'audio',{'provider':'openrouter','model':'audio:free'})['text'],'테스트 음성')
   url,payload,_=request.call_args.args
   self.assertTrue(url.endswith('/chat/completions'))
   self.assertEqual(payload['messages'][0]['content'][1]['type'],'input_audio')
   from tokensaver_docs.providers import PROMPT
   self.assertEqual(payload['messages'][0]['content'][0]['text'], PROMPT)

 def test_large_image_supplies_readable_detail_views(self):
  with tempfile.TemporaryDirectory() as folder:
   path=Path(folder)/'sample.png';Image.new('RGB',(2172,2896),'white').save(path)
   model={'id':'vision:free','pricing':{'prompt':'0','completion':'0'},'architecture':{'input_modalities':['image']}}
   response={'choices':[{'finish_reason':'stop','message':{'content':'전사'}}]}
   with patch.dict('os.environ',{'OPENROUTER_API_KEY':'test'}),patch('tokensaver_docs.providers.list_models',return_value=[model]),patch('tokensaver_docs.providers.request_json',return_value=response) as request:
    generate(path,'image',{'provider':'openrouter','model':'vision:free'})
   images=[p for p in request.call_args.args[1]['messages'][0]['content'] if p['type']=='image_url']
   self.assertGreater(len(images),1)
   self.assertTrue(all(p['image_url']['detail']=='high' for p in images))
   prompt=request.call_args.args[1]['messages'][0]['content'][0]['text']
   self.assertIn('image_text',prompt)
   self.assertIn('image_description',prompt)

 def test_cli_providers_receive_image_description_prompt(self):
  with tempfile.TemporaryDirectory() as folder:
   path=Path(folder)/'image.png';path.write_bytes(b'image')
   codex='\n'.join(json.dumps(x) for x in [{'type':'item.completed','item':{'type':'agent_message','text':'{}'}},{'type':'turn.completed'}])
   claude=json.dumps({'subtype':'success','is_error':False,'result':'{}'})
   for provider,output in [('codex',codex),('claude',claude)]:
    with patch('tokensaver_docs.providers.subprocess.run',return_value=subprocess.CompletedProcess([],0,output,'')) as run:
     generate(path,'image',{'provider':provider,'model':'selected'})
    prompt=run.call_args.kwargs['input']
    self.assertIn('image_text',prompt)
    self.assertIn('image_description',prompt)

 def test_opencode_uses_selected_model_project_context_and_private_diagnostics(self):
  from tokensaver_docs.providers import ConversionError
  with tempfile.TemporaryDirectory() as folder:
   path=Path(folder)/'news.png';path.write_bytes(b'image')
   output=json.dumps({'type':'text','part':{'text':'{"image_text":"headline","image_description":"news page"}'}})
   completed=subprocess.CompletedProcess([],0,output,'')
   def run_opencode(args, **kwargs):
    agent_name=args[args.index('--agent')+1]
    agent_file=Path(kwargs['cwd'])/'.opencode'/'agents'/(agent_name+'.md')
    self.assertTrue(agent_file.is_file())
    self.assertIn('effect: deny',agent_file.read_text(encoding='utf-8'))
    self.assertEqual(kwargs['env'].get('OPENCODE_CONFIG_DIR'),os.environ.get('OPENCODE_CONFIG_DIR'))
    return completed
   with (
    patch('tokensaver_docs.providers.shutil.which',return_value='/usr/bin/opencode'),
    patch('tokensaver_docs.providers.subprocess.run',side_effect=run_opencode) as run,
   ):
    result=generate(path,'image',{'provider':'opencode','model':'deepseek/deepseek-v4.1-flash-free'})
   self.assertIn('headline',result['text'])
   args=run.call_args.args[0]
   self.assertIn('--model',args)
   self.assertEqual(args[args.index('--model')+1],'deepseek/deepseek-v4.1-flash-free')
   self.assertEqual(Path(run.call_args.kwargs['cwd']).resolve(),path.parent.resolve())
   self.assertIn('--file',args)
   self.assertEqual(args[args.index('--file')+1],str(path.resolve()))
   self.assertFalse(list((path.parent/'.opencode'/'agents').glob('tokensaver-vision-*.md')))
   failed=subprocess.CompletedProcess([],1,'','401 Unauthorized: private credential detail')
   with (
    patch('tokensaver_docs.providers.shutil.which',return_value='/usr/bin/opencode'),
    patch('tokensaver_docs.providers.subprocess.run',return_value=failed),
   ):
    with self.assertRaisesRegex(ConversionError,'인증 또는 계정 권한 오류'):
     generate(path,'image',{'provider':'opencode','model':'deepseek/deepseek-v4.1-flash-free'})


 def test_opencode_classifies_image_engine_rejection_without_leaking_details(self):
  from tokensaver_docs.providers import ConversionError
  message='Upstream request failed: [invalid_request_error] image input is not available on this engine (request_id: gw-private-request-id) api_key=private-value'
  outputs=[
   subprocess.CompletedProcess([],1,'',message),
   subprocess.CompletedProcess([],1,json.dumps({
    'type':'error','error':{'data':{'message':message}}
   }),''),
  ]
  with tempfile.TemporaryDirectory() as folder:
   path=Path(folder)/'news.png';Image.new('RGB',(32,32),'white').save(path)
   for completed in outputs:
    with self.subTest(stdout=bool(completed.stdout)), \
      patch('tokensaver_docs.providers.shutil.which',return_value='/usr/bin/opencode'), \
      patch('tokensaver_docs.providers.subprocess.run',return_value=completed) as run:
     with self.assertRaises(ConversionError) as caught:
      generate(path,'image',{'provider':'opencode','model':'deepseek/deepseek-v4.1-flash-free'})
     error=str(caught.exception)
     self.assertIn('이미지 입력을 거부했습니다',error)
     self.assertIn('파일 첨부 문제로 단정할 수 없습니다',error)
     self.assertNotIn('gw-private-request-id',error)
     self.assertNotIn('private-value',error)
     self.assertEqual(run.call_count,1)
     args=run.call_args.args[0]
     self.assertEqual(args[args.index('--model')+1],'deepseek/deepseek-v4.1-flash-free')
     self.assertEqual(args[args.index('--file')+1],str(path.resolve()))
     self.assertFalse(list((path.parent/'.opencode'/'agents').glob('tokensaver-vision-*.md')))


@unittest.skipUnless(os.environ.get('TOKENSAVER_OPENCODE_LIVE_TEST') == '1',
                     'set TOKENSAVER_OPENCODE_LIVE_TEST=1 to call the authenticated OpenCode CLI')
class OpenCodeLiveImageTests(unittest.TestCase):
 def test_selected_opencode_model_reads_an_attached_image(self):
  """Optional live test; accepts a local image path and defaults to a generated fixture.

  Set TOKENSAVER_OPENCODE_LIVE_MODEL to override the DeepSeek default.
  Set TOKENSAVER_OPENCODE_LIVE_IMAGE to test an existing file such as news.png.
  Set TOKENSAVER_OPENCODE_LIVE_EXPECT_TEXT to assert an expected OCR substring.

  Run with:
    TOKENSAVER_OPENCODE_LIVE_TEST=1 python -m unittest discover -s tests -p test_provider_fixes.py -v
  """
  if not shutil.which('opencode'):
   self.skipTest('OpenCode CLI is not installed')
  model=os.environ.get('TOKENSAVER_OPENCODE_LIVE_MODEL','opencode/deepseek-v4.1-flash-free')
  expected=os.environ.get('TOKENSAVER_OPENCODE_LIVE_EXPECT_TEXT')
  with tempfile.TemporaryDirectory(prefix='tokensaver-opencode-live-') as folder:
   source=os.environ.get('TOKENSAVER_OPENCODE_LIVE_IMAGE')
   if source:
    path=Path(source).expanduser().resolve()
    if not path.is_file():
     self.fail('TOKENSAVER_OPENCODE_LIVE_IMAGE does not point to a file')
   else:
    path=Path(folder)/'tokensaver-live-image.png'
    image=Image.new('RGB',(1280,800),'white')
    draw=ImageDraw.Draw(image)
    draw.rectangle((70,70,500,420),fill='#e53935')
    draw.ellipse((700,90,1130,520),fill='#1565c0')
    font=ImageFont.load_default(size=76)
    draw.text((80,650),'TOKENSAVER 8274',fill='black',font=font)
    image.save(path)
    expected=expected or 'TOKENSAVER 8274'
   with Image.open(path) as opened:
    opened.verify()
   result=generate(path,'image',{'provider':'opencode','model':model})
   payload=json.loads(result['text'])
   self.assertIsInstance(payload.get('image_text'),str)
   self.assertIsInstance(payload.get('image_description'),str)
   if expected:
    normalized=''.join(char.casefold() for char in payload['image_text'] if char.isalnum())
    expected_normalized=''.join(char.casefold() for char in expected if char.isalnum())
    self.assertIn(expected_normalized,normalized,result['text'])
   self.assertTrue(payload['image_description'].strip())
