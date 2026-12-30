# SPDX-License-Identifier: MIT
# Copyright (c) 2026 winter0123 and tokensaver-docs contributors
"""Prepare documents and report an explicit image-content choice."""
import json
import tempfile
from pathlib import Path
from .engine import DOCUMENTS, IMAGES, convert, discover
from .shared_cache import cache_root
from .storage import load_profiles, load_state, digest


def _needs_image_choice(source, output):
    for path in discover(Path(source), Path(output)):
        if path.suffix.lower() in ('.html', '.htm'):
            from bs4 import BeautifulSoup
            from .html_document import LIMIT, decode_html
            if path.stat().st_size > LIMIT:
                return True
            try:
                document = BeautifulSoup(decode_html(path.read_bytes()), 'html.parser')
                if document.find(['img', 'picture', 'canvas', 'svg', 'iframe', 'script']):
                    return True
            except (OSError, ValueError):
                return True
        elif path.suffix.lower() in IMAGES:
            return True
        elif path.suffix.lower() in DOCUMENTS:
            from .extractors import extract
            try:
                with tempfile.TemporaryDirectory(prefix='tokensaver-docs-inspect-') as temp:
                    for unit in extract(path, Path(temp), embedded_pdf_images=True):
                        if unit.get('kind') == 'image' or any(word in unit.get('warning', '') for word in ('이미지', '그림', '차트', '도형', '개체')):
                            return True
            except Exception:
                # Unknown content must not be assumed to contain no images.
                return True
    return False


_UNSET = object()


def _choice(status, question, details, **metadata):
    return {'status': status, 'question': question,
            'choices': [d['label'] for d in details], 'choice_details': details,
            'ai_calls': 0, **metadata,
            'next': 'Ask the user using question and choice_details. Do not choose or send images on their behalf. Retry with their explicit image_mode/model choice. Never request API keys in chat.'}


def _model_choice(status, question, **metadata):
    return _choice(status, question, [
        {'label': '모델 바꾸기', 'action': 'select_model', 'description': '이미지 지원 모델을 선택해 이미지·이미지 속 글자·설명을 MD에 넣어요. 외부 서비스를 사용하면 이미지가 전송돼요.'},
        {'label': '[이미지]와 저장 경로만 표시', 'image_mode': 'save-path', 'description': '이미지를 별도 파일로 저장하고 Markdown에는 [이미지]와 상대 저장 경로만 표시해요.'},
    ], **metadata)


def preference_profile(settings):
    if not settings or settings['image_mode'] != 'analyze':
        return None
    stored = {
        'provider': ('local' if settings['runtime'] == 'local'
                     else 'opencode' if settings['runtime'] == 'opencode'
                     else settings['provider']),
        'model': (settings['provider'] + '/' + settings['model']
                  if settings['runtime'] == 'opencode'
                  else settings['model'])}
    if stored['provider'] == 'local':
        stored.update(endpoint=settings['endpoint'], network_policy=settings['network_policy'])
    return stored


def prepare_documents(source, output=None, *, transcribe_images=_UNSET,
                      image_mode=None, model_provider=None, model=None,
                      allow_unverified_model=False, onboarding=False, project=None,
                      image_region=None):
    """Create one user-facing conversion; project is retained for compatibility, archiving is explicit."""
    output_explicit = output is not None
    source_path = Path(source).resolve()
    output = (source_path if source_path.is_dir() else source_path.parent) if output is None else output
    strict = onboarding or image_mode is not None or model_provider is not None or model is not None
    if transcribe_images is _UNSET:
        transcribe_images = None if strict else False
    if transcribe_images is not None and type(transcribe_images) is not bool:
        raise ValueError('이미지 내용 정리 선택은 true 또는 false여야 합니다.')
    if type(allow_unverified_model) is not bool or type(onboarding) is not bool:
        raise ValueError('확인되지 않은 모델 사용과 최초 안내는 true 또는 false여야 합니다.')
    if image_mode not in (None, 'analyze', 'preserve', 'placeholder', 'save-path'):
        raise ValueError('이미지 처리 방식은 analyze, preserve, placeholder 중 선택하세요.')
    legacy_mode = None if transcribe_images is None else 'analyze' if transcribe_images else 'preserve'
    if image_mode is not None and legacy_mode is not None and image_mode != legacy_mode:
        raise ValueError('이미지 처리 선택이 서로 다릅니다.')
    mode = image_mode or legacy_mode
    automatic = onboarding and mode is None and model_provider is None and model is None
    pending_images = False
    settings_warning = False
    save_before_analysis = False
    saved_preferences = None
    if strict:
        from .workflow import load_preferences
        try:
            saved_preferences = load_preferences()
        except ValueError:
            if not automatic:
                raise
            settings_warning = True
        if mode is None and saved_preferences:
            mode = saved_preferences['image_mode']
        # A persisted model, not a fresh one-time override, is selected
        # automatically on every future conversion.
    if bool(model_provider) != bool(model):
        raise ValueError('이번에 사용할 제공자와 모델을 함께 지정하세요.')
    override = None
    if model_provider is not None or model is not None:
        from .model_setup import validate_image_profile
        override = validate_image_profile({'provider': model_provider, 'model': model})
    selected = None
    if strict:
        from .model_setup import load_model_selection
        stored = preference_profile(saved_preferences)
        selected = override or stored or (load_model_selection() if mode == 'analyze' else None)
        has_images = mode in (None, 'analyze') and _needs_image_choice(source, output)
        if mode == 'auto':
            automatic = True
            mode = None
            has_images = _needs_image_choice(source, output)
        if mode == 'analyze' and has_images and stored and selected == stored and saved_preferences['model'] == 'auto':
            from .providers import automatic_image_model
            candidate = automatic_image_model(stored['provider'], provider=saved_preferences['provider'])
            if candidate:
                stored = selected = {**stored, 'model': candidate, 'automatic': True}
            else:
                pending_images = True
                mode = 'preserve'
        if automatic and mode is None:
            pending_images = has_images
            mode = 'preserve'
        if has_images and mode == 'analyze':
            if not selected:
                return _model_choice('configuration_required', '이미지 처리 모델이 아직 선택되지 않았어요. 모델을 선택하거나 이미지 위치에 [이미지]만 표시할 수 있어요.')
            from .providers import inspect_image_model
            report = inspect_image_model({k: v for k, v in selected.items() if k != 'automatic'})
            metadata = {'model': selected, 'model_support': report}
            # Persistent preferences are not an invitation to ask the user to
            # reselect every time. Let the same provider handle the request;
            # unsupported/failed calls report an error without automatic
            # fallback or silently changing the saved preference.
            saved_selection = bool(stored is not None and selected == stored)
            if report['capability'] == 'unsupported':
                return _model_choice('model_incompatible', '선택한 모델은 이미지를 읽을 수 없어요. 이미지 속 글자와 내용을 MD에 담으려면 모델을 바꾸거나 이미지 파일을 저장하고 경로만 표시할 수 있어요. 어떻게 처리할까요?', **metadata)
            if report.get('reason') == 'lookup_failed' and not saved_selection:
                return _model_choice('model_lookup_failed', '모델 정보를 조회하지 못했어요. 이미지 지원 여부를 확인한 뒤 모델을 선택하거나 [이미지]로 표시하고 계속할 수 있어요.', **metadata)
            # The model was explicitly selected in saved user preferences.
            # Generic local catalogs often cannot attest vision support; let
            # the chosen local model run and report any model-side failure.
            if report['capability'] == 'unknown' and not (allow_unverified_model or saved_selection):
                return _model_choice('model_support_unknown', '선택한 모델의 이미지 지원 여부를 확인할 수 없어요. 확인 가능한 모델로 바꾸거나 [이미지]로 표시하고 계속할 수 있어요.', **metadata)
            if selected['provider'] == 'openrouter' and report['price'] != 'free' and not saved_selection:
                return _model_choice('model_price_unverified', '선택한 모델의 무료 이용 조건이 확인되지 않아 이미지 전송을 중단했어요. 무료 이미지 모델로 바꾸거나 [이미지]로 표시하고 계속할 수 있어요.', **metadata)
        save_before_analysis = automatic and has_images and mode == 'analyze' and bool(selected)
        profiles = {'image': selected} if mode == 'analyze' and selected else {}
        options = {'image_mode': mode}
        if mode == 'analyze' and selected:
            options['image_model_key'] = digest(json.dumps(selected, sort_keys=True).encode())
    else:
        if mode is None:
            if _needs_image_choice(source, output):
                return _choice('choice_required', '이미지를 MD에 어떻게 담을까요?', [
                    {'label': '이미지·글자·설명 넣기', 'image_mode': 'analyze', 'description': '이미지와 글자·설명을 넣어요. 선택한 서비스에 이미지가 전송될 수 있어요.'},
                    {'label': '이미지만 넣기', 'image_mode': 'preserve', 'description': '이미지만 표시하고 글자와 설명은 만들지 않아요.'},
                ])
            transcribe_images = False
        configured = load_profiles() if transcribe_images else {}
        profiles = {'image': configured['image']} if configured.get('image') else {}
        options = {'transcribe_images': transcribe_images}
    if project and profiles.get('image', {}).get('provider') == 'opencode':
        project_root = Path(project).resolve()
        if not project_root.is_dir():
            raise ValueError('OpenCode 프로젝트 디렉터리를 찾을 수 없습니다.')
        profiles['image'] = {**profiles['image'], 'project_dir': str(project_root)}
    transcribe_images = mode == 'analyze' if strict else transcribe_images
    source_root = source_path if source_path.is_dir() else source_path.parent
    html_output_to_source = not output_explicit or Path(output).resolve() == source_root.resolve()
    state_root = source_root if html_output_to_source else Path(output)
    if save_before_analysis and not load_state(state_root)['records']:
        # The user can open the local text and assets even if vision stops midway.
        convert(Path(source), Path(output), cache_dir=cache_root(), image_mode='preserve', html_output_to_source=html_output_to_source)
    records = convert(Path(source), Path(output), profiles=profiles, cache_dir=cache_root(), html_output_to_source=html_output_to_source, image_region=image_region, **options)
    status = 'no_files' if not records else 'partial' if any(r['status'] not in ('완료', '확인필요') for r in records) else 'needs_review' if any(r['status']=='확인필요' for r in records) else 'ready'
    missing_model = bool(transcribe_images and any(r.get('image_configuration_required', False) for r in records))
    has_errors = any(r.get('image_errors', False) or r['status'] in ('실패', '충돌') for r in records)
    if missing_model and not has_errors:
        status = 'configuration_required'
    result = {'status': status, 'total': len(records), 'files': [], 'truncated': False,
              'ai_calls': sum(r.get('ai_calls', 0) for r in records),
              'next': ('Ask the user to choose an image provider and model, then retry with the same paths. Never request API keys in chat.' if missing_model else 'Return output paths and status. For questions use context_documents on the same source/output. Never read raw HTML/Base64 or write a converter.')}
    if settings_warning:
        result['settings_warning'] = 'invalid_saved_preferences'
    if pending_images and any(r.get('untranscribed_images', 0) for r in records):
        result['image_analysis'] = 'pending_authorized_model'
        if source_path.is_file() and source_path.suffix.lower() in IMAGES:
            result['next'] = ("Image conversion is NOT complete: original image and Markdown path are preserved, but image text/description are pending. Follow the tokensaver-docs Skill image-model setup: select a service and catalog model, obtain destination disclosure/authorization once, then rerun tokensaver_docs_prepare on the same source with image_mode=analyze and that model. Image-content extraction is part of the requested Markdown conversion; do not ask whether to add it. Reuse an already configured and authorized model. The active agent must complete this authorized image-analysis step; do not ask whether to add the extracted content. Do not use an unapproved native vision fallback.")
        else:
            result['next'] = ('Image conversion is NOT complete: embedded image text could not be generated yet; the original image preview and Markdown reference are preserved. Follow the tokensaver-docs Skill image-model setup: select service and an actual catalog model, obtain the required destination disclosure/authorization once, then rerun tokensaver_docs_prepare on the same source with image_mode=analyze and that exact model. The requested Markdown conversion already includes image-content extraction, so no follow-up consent question is needed.')
    if has_errors and missing_model:
        result['next'] += ' Some images also failed for other reasons; check file warnings.'
    for record in records:
        result['files'].append(record)
        if len(json.dumps(result, ensure_ascii=False)) > 6000:
            result['files'].pop()
            result['truncated'] = True
            result['next'] += ' The file list is truncated; use status with the output directory to see all recorded results.'
            break
    return result
