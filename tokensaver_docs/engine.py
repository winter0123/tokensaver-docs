# SPDX-License-Identifier: MIT
# Copyright (c) 2026 winter0123 and tokensaver-docs contributors
"""구간 단위 변환, 충돌 방지, 중단 후 재개."""

import json
import os
import tempfile
from contextlib import contextmanager
from pathlib import Path

from . import media, providers
from .extractors import extract, image_units
from .storage import digest, file_hash, load_state, save_state, publish_new

IMAGES = {'.png', '.jpg', '.jpeg', '.webp', '.bmp', '.tif', '.tiff', '.gif'}
AUDIO = {'.wav', '.mp3', '.m4a', '.ogg', '.flac', '.aac', '.mp4'}
DOCUMENTS = {'.pdf', '.docx', '.xlsx', '.html', '.htm'}
SUPPORTED = IMAGES | AUDIO | DOCUMENTS
EXCLUDED = {'.git', '.venv', '.worker-context', '__pycache__', '.tokensaver-docs', 'node_modules', 'converted'}


def discover(source: Path, output: Path, *, include_markdown: bool = False) -> list[Path]:
    source, output = Path(source).absolute(), Path(output).resolve()
    if source.is_symlink():
        raise ValueError('입력 심볼릭 링크는 따라가지 않습니다.')
    if source.is_file():
        return [source]
    if not source.is_dir():
        raise ValueError('입력 파일 또는 폴더가 없습니다.')
    import os
    found = []
    for directory, dirs, files in os.walk(source, followlinks=False):
        base = Path(directory)
        dirs[:] = [d for d in dirs if d not in EXCLUDED and not d.startswith('.') and not (base / d).is_symlink() and (source.resolve() == output or not (base / d).resolve().is_relative_to(output))]
        manifest = base / '.tokensaver-docs-images.json'
        generated_images = set()
        if manifest.is_file() and not manifest.is_symlink():
            try:
                names = json.loads(manifest.read_text(encoding='utf-8'))
                if isinstance(names, list) and all(isinstance(name, str) for name in names):
                    generated_images = set(names)
            except (OSError, ValueError):
                pass
        for name in files:
            p = base / name
            if name not in generated_images and not p.is_symlink() and (p.suffix.lower() in SUPPORTED or (include_markdown and p.suffix.lower() == '.md')) and (source.resolve() == output or not p.resolve().is_relative_to(output)):
                found.append(p)
    return sorted(found)


@contextmanager
def output_lock(output: Path):
    import os
    output.mkdir(parents=True, exist_ok=True)
    cache = output / '.tokensaver-docs'
    if cache.is_symlink():
        raise ValueError('캐시 폴더 심볼릭 링크는 허용하지 않습니다.')
    cache.mkdir(exist_ok=True)
    lock = cache / 'lock'
    if lock.is_symlink():
        raise ValueError('잠금 파일 심볼릭 링크는 허용하지 않습니다.')
    with lock.open('a+b') as f:
        try:
            if os.name == 'nt':
                import msvcrt
                f.seek(0, 2)
                if f.tell() == 0:
                    f.write(b'\0')
                    f.flush()
                f.seek(0)
                msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except (BlockingIOError, OSError):
            raise ValueError('같은 출력 폴더에서 다른 변환이 실행 중입니다.') from None
        try:
            yield
        finally:
            if os.name == 'nt':
                f.seek(0)
                msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(f, fcntl.LOCK_UN)


def units(path: Path, folder: Path, vision_pages: set[int], chunk_seconds: int, *, embedded_pdf_images=False):
    suffix = path.suffix.lower()
    if suffix in DOCUMENTS:
        yield from extract(path, folder, vision_pages, embedded_pdf_images=embedded_pdf_images)
    elif suffix in IMAGES:
        yield from image_units('image', '이미지 전사', path, folder)
    elif suffix in AUDIO:
        pcm = media.pcm_audio(path, folder / '원본.wav')
        for i, (start, end) in enumerate(media.intervals(media.duration(pcm), chunk_seconds, 1)):
            yield {'id': f'audio-{i}', 'title': f'오디오 {start:.3f}–{end:.3f}초', 'kind': 'audio', 'path': pcm, 'start': start, 'end': end}
    else:
        raise ValueError('지원하지 않는 형식입니다. .doc/.xls는 .docx/.xlsx로 저장한 사본을 사용하세요.')


def resolve_image_mode(image_mode, transcribe_images):
    if transcribe_images is not None and type(transcribe_images) is not bool:
        raise ValueError('이미지 내용 정리 선택은 true 또는 false여야 합니다.')
    if image_mode is not None:
        if image_mode not in ('analyze', 'preserve', 'placeholder', 'save-path'):
            raise ValueError('이미지 처리 방식이 올바르지 않습니다.')
        legacy = 'analyze' if transcribe_images else 'preserve'
        if transcribe_images is not None and image_mode != legacy:
            raise ValueError('이미지 처리 방식과 기존 이미지 선택이 서로 다릅니다.')
    return image_mode


def convert(source: Path, output: Path, *, profiles: dict | None = None,
            vision_pages: set[int] | None = None, chunk_seconds: int = 60,
            cache_dir: Path | None = None, refresh: bool = False,
            transcribe_images: bool | None = None, source_root: Path | None = None,
            image_mode: str | None = None, image_model_key: str | None = None,
            image_region: list[float] | None = None,
            html_output_to_source: bool = True) -> list[dict]:
    image_mode = resolve_image_mode(image_mode, transcribe_images)
    if image_mode == 'analyze' and image_model_key is None and (profile := (profiles or {}).get('image')):
        image_model_key = digest(json.dumps(profile, sort_keys=True).encode())
    if image_mode is not None:
        transcribe_images = image_mode == 'analyze'
    if cache_dir is not None and image_region is None:
        from .shared_cache import convert_shared
        return convert_shared(source, output, cache_dir=cache_dir, refresh=refresh,
                              profiles=profiles, vision_pages=vision_pages, chunk_seconds=chunk_seconds, transcribe_images=transcribe_images, source_root=source_root, image_mode=image_mode, image_model_key=image_model_key, html_output_to_source=html_output_to_source)
    source, output = Path(source), Path(output)
    if any(p.suffix.lower() in ('.html', '.htm') for p in discover(source, output)):
        from .html_document import convert_html, checked_folder
        from .shared_cache import UnitStore
        root = Path(source_root).resolve() if source_root is not None else (source.resolve() if source.is_dir() else source.resolve().parent)
        results = []
        failed_units, refreshed_units = {}, {}
        image_store = None
        if transcribe_images:
            if source.is_symlink() or output.is_symlink() or (source.resolve().is_relative_to(output.resolve()) and output.resolve() != root):
                raise ValueError('입력·출력 경로를 확인하세요.')
            cache_root = root if html_output_to_source else output
            cache = checked_folder(cache_root / '.tokensaver-docs/html-cache', cache_root)
            image_store = UnitStore(cache, refresh=refresh, failures=failed_units, successes=refreshed_units, image_model_key=image_model_key)
        html_output = root if html_output_to_source else output
        html_cache = html_output / '.tokensaver-docs/html-cache'
        for path in discover(source, output):
            path = path.resolve()
            if path.suffix.lower() in ('.html', '.htm'):
                try:
                    results.append(convert_html(path, html_output, cache_dir=html_cache, source_root=root, profiles=profiles, transcribe_images=transcribe_images, refresh=refresh, failed_units=failed_units, refreshed_units=refreshed_units, image_mode=image_mode, image_model_key=image_model_key))
                except (ValueError, OSError) as error:
                    results.append({'file': str(path), 'status': '실패', 'detail': str(error)})
            else:
                results.extend(_convert_local(path, output, source_root=root, profiles=profiles, vision_pages=vision_pages, chunk_seconds=chunk_seconds, refresh=refresh, transcribe_images=transcribe_images, image_store=image_store, image_mode=image_mode, image_model_key=image_model_key, image_region=image_region))
        return results
    return _convert_local(source, output, profiles=profiles, vision_pages=vision_pages, chunk_seconds=chunk_seconds, refresh=refresh, transcribe_images=transcribe_images, source_root=source_root, image_mode=image_mode, image_model_key=image_model_key, image_region=image_region)


def format_version(path: Path) -> int:
    # XLSX v5 changes the sheet output from cell-address rows to a grid table.
    # PDF v10 uses rendered font sizes for heading and paragraph detection.
    # Rebuild cached PDF units produced with nominal (often 1pt) font sizes.
    if path.suffix.lower() == '.xlsx':
        return 5
    if path.suffix.lower() == '.pdf':
        return 10
    if path.suffix.lower() == '.docx':
        return 4
    if path.suffix.lower() in IMAGES:
        return 3
    if path.suffix.lower() in AUDIO:
        return 2
    return 4


def image_link(source: Path, output: Path, target: Path, *, path_only=False, alt=None) -> str:
    from .html_document import checked_folder, store_image, register_generated_image
    assets = checked_folder(target.parent / 'images', output)
    saved = store_image(assets, source.read_bytes())
    register_generated_image(assets, saved)
    relative = Path(os.path.relpath(saved, target.parent)).as_posix()
    if path_only:
        return f'`{relative}`\n\n'
    if alt is None:
        alt = source.name.replace('\\', '\\\\').replace('[', '\\[').replace(']', '\\]').replace('\n', ' ').replace('\r', ' ')
    return '![' + alt + '](' + relative + ')\n\n'


def crop_image_region(source: Path, region: list[float], folder: Path) -> Path:
    from PIL import Image, ImageOps
    if (not isinstance(region, list) or len(region) != 4
            or any(not isinstance(value, (int, float)) or isinstance(value, bool) or not 0 <= value <= 1 for value in region)
            or region[0] >= region[2] or region[1] >= region[3]):
        raise ValueError('이미지 영역 좌표가 올바르지 않습니다.')
    with Image.open(source) as original:
        image = ImageOps.exif_transpose(original)
        width, height = image.size
        box = (round(region[0] * width), round(region[1] * height),
               round(region[2] * width), round(region[3] * height))
        if box[2] - box[0] < 2 or box[3] - box[1] < 2:
            raise ValueError('이미지 영역이 너무 작습니다.')
        cropped = folder / 'image-region.png'
        image.convert('RGB').crop(box).save(cropped, format='PNG', optimize=True)
    return cropped


def _convert_local(source: Path, output: Path, *, profiles: dict | None = None,
                   vision_pages: set[int] | None = None, chunk_seconds: int = 60,
                   source_root: Path | None = None, refresh: bool = False, unit_store=None,
                   shared_key: str | None = None, transcribe_images: bool | None = None,
                   image_store=None, image_mode: str | None = None, image_model_key: str | None = None,
                   image_region: list[float] | None = None) -> list[dict]:
    if Path(source).is_symlink():
        raise ValueError('입력 심볼릭 링크는 따라가지 않습니다.')
    source, output = Path(source).resolve(), Path(output).absolute()
    if output.is_symlink():
        raise ValueError('출력 폴더 심볼릭 링크는 허용하지 않습니다.')
    output = output.resolve()
    root = source_root.resolve() if source_root is not None else (source if source.is_dir() else source.parent)
    same_folder = output == root and source.is_relative_to(root)
    if not same_folder and (source == output or source.is_relative_to(output)):
        raise ValueError('출력 폴더는 입력 파일 또는 그 상위 폴더와 달라야 합니다.')
    if chunk_seconds <= 1 or chunk_seconds > 300:
        raise ValueError('오디오 구간은 2~300초로 지정하세요.')
    files = discover(source, output)
    profiles, vision_pages = profiles or {}, vision_pages or set()
    results = []
    with output_lock(output):
        state = load_state(output)
        for path in files:
            relative = str(path.relative_to(root)) + '.md'
            target = output / relative
            previous = state['records'].get(relative)
            current = output / (previous.get('current_output', relative) if previous else relative)
            conflict = (target.is_symlink() or not target.resolve().is_relative_to(output)
                        or current.is_symlink() or not current.resolve().is_relative_to(output)
                        or (previous and previous.get('source') != str(path)))
            if conflict:
                results.append({'file': str(path), 'output': str(target), 'status': '충돌', 'detail': '기존 결과 또는 사용자 편집을 보존했습니다. 다른 출력 폴더를 선택하세요.'})
                continue
            try:
                if path.stat().st_size > 100 * 1024 * 1024:
                    raise ValueError('원본이 100MiB를 초과합니다. 파일을 나눠 주세요.')
                kind = 'audio' if path.suffix.lower() in AUDIO else 'image'
                effective = {kind: profiles[kind]} if kind in profiles else {}
                source_image_link = ''
                if path.suffix.lower() in IMAGES and image_mode != 'placeholder' and image_region is None:
                    source_image_link = image_link(path, output, target, path_only=image_mode == 'save-path')
                elif path.suffix.lower() in IMAGES and image_region is not None and image_mode != 'save-path':
                    with tempfile.TemporaryDirectory(prefix='tokensaver-docs-image-crop-') as temporary:
                        try:
                            cropped = crop_image_region(path, image_region, Path(temporary))
                            source_image_link = image_link(cropped, output, target, alt='사진 영역')
                        except (ValueError, OSError):
                            source_image_link = image_link(path, output, target)
                local_files = None
                if kind == 'audio' and effective.get(kind, {}).get('provider') == 'whisper.cpp':
                    model_path, binary = providers.whisper_paths(effective[kind]['model'])
                    local_files = {'model': file_hash(model_path), 'binary': file_hash(Path(binary))}
                # Output policy changes invalidate prior format-specific results.
                signature_data = {'source': file_hash(path), 'profiles': effective, 'pages': sorted(vision_pages) if path.suffix.lower() == '.pdf' else [], 'chunk': chunk_seconds if kind == 'audio' else None, 'version': format_version(path), 'prompt': providers.PROMPT_VERSION}
                if kind == 'image':
                    signature_data['image_policy'] = providers.IMAGE_PROMPT_VERSION
                    if image_region is not None:
                        signature_data['image_region'] = image_region
                    if transcribe_images is not None:
                        signature_data['image_analysis'] = transcribe_images
                    if image_mode is not None:
                        signature_data['image_mode'] = image_mode
                    if image_model_key is not None:
                        signature_data['image_model_key'] = image_model_key
                if local_files:
                    signature_data['local_files'] = local_files
                signature = digest(json.dumps(signature_data, sort_keys=True).encode())
                linked_assets = path.suffix.lower() in ('.docx', '.xlsx', '.pdf')
                reassemble_assets = bool(linked_assets and previous and previous.get('linked_images', previous.get('images', 0)))
                if unit_store is not None and not reassemble_assets and not refresh and previous and previous.get('status') in ('완료','확인필요') and current.is_file() and previous.get('output_hash') == file_hash(current):
                    if previous.get('signature') == signature or (shared_key and previous.get('shared_key') == shared_key):
                        results.append({'file':str(path), 'output':str(current), 'status':previous['status'], 'ai_calls':0, 'cached':True, **{k: previous[k] for k in ('images', 'untranscribed_images', 'image_configuration_required', 'image_errors', 'image_mode') if k in previous}})
                        continue
                    if not previous.get('shared_key') and ('source_hash' not in previous or previous['source_hash'] == signature_data['source']):
                        results.append({'file':str(path), 'output':str(current), 'status':'차단', 'detail':'이전 원본 연결을 검증할 수 없습니다. 결과를 보존했습니다. 필요하면 --refresh로 다시 변환하세요.'})
                        continue
                if not refresh and not reassemble_assets and previous and previous.get('signature') == signature and previous.get('status') in ('완료', '확인필요') and current.is_file() and previous.get('output_hash') == file_hash(current):
                    results.append({'file': str(path), 'output': str(current), 'status': previous['status'], 'ai_calls': 0, 'cached': True, **{k: previous[k] for k in ('images', 'untranscribed_images', 'image_configuration_required', 'image_errors', 'image_mode') if k in previous}})
                    continue
                record = previous if not refresh and previous and previous.get('signature') == signature else {'source': str(path), 'signature': signature, 'units': {}, 'output_hash': previous.get('output_hash') if previous else None, 'output_history': list(previous.get('output_history', [])) if previous else []}
                if previous and 'current_output' not in record:
                    record['current_output'] = previous.get('current_output', relative)
                state['records'][relative] = record
                record['source_hash'] = signature_data['source']
                parts, failures, warnings, ai_calls = [], [], [], 0
                part_separators = []
                def add_part(value, separator='\n'):
                    parts.append(value)
                    if path.suffix.lower() == '.pdf':
                        part_separators.append(separator)
                images = linked_images = untranscribed = image_errors = 0
                image_configuration_required = False
                if source_image_link and image_mode != 'analyze':
                    add_part(source_image_link)
                with tempfile.TemporaryDirectory(prefix='tokensaver-docs-media-') as temporary:
                    folder = Path(temporary)
                    unit_options = {'embedded_pdf_images': True} if path.suffix.lower() == '.pdf' and image_mode != 'placeholder' else {}
                    conversion_units = ([{'id': 'image', 'title': '이미지', 'kind': 'image'}]
                                        if image_mode in ('placeholder', 'save-path') and path.suffix.lower() in IMAGES
                                        else units(path, folder, vision_pages, chunk_seconds, **unit_options))
                    for unit in conversion_units:
                        warning = unit.get('warning', '')
                        if warning:
                            warnings.append(warning)
                        if warning and unit.get('title') in ('확인 사항', '내장 개체'):
                            continue
                        key = unit['id']
                        unit_link = ''
                        rendered_page = None
                        if unit.get('kind') == 'image':
                            if image_mode == 'save-path' and source_image_link:
                                images += 1
                                untranscribed += 1
                                continue
                            images += 1
                            if image_mode != 'placeholder' and path.suffix.lower() in ('.docx', '.xlsx') and unit.get('original_image'):
                                unit_link = image_link(unit['original_image'], output, target, path_only=image_mode == 'save-path', alt='')
                                linked_images += 1
                            elif image_mode != 'placeholder' and path.suffix.lower() == '.pdf' and unit.get('pdf_embedded_image') and unit.get('path'):
                                unit_link = image_link(unit['path'], output, target, path_only=image_mode == 'save-path', alt='')
                                linked_images += 1
                            if 'pdf_page' in unit and image_mode != 'placeholder':
                                try:
                                    rendered_page = media.pdf_image(path, unit['pdf_page'], folder)
                                    unit_link = image_link(rendered_page, output, target, path_only=image_mode == 'save-path', alt='')
                                    linked_images += 1
                                except (ValueError, RuntimeError, OSError):
                                    untranscribed += 1
                                    image_errors += 1
                                    failures.append('실패')
                                    continue
                            if image_mode == 'placeholder':
                                untranscribed += 1
                                warnings.append('이미지 내용 정리 안 함: 이미지 위치만 표시했습니다.')
                                add_part('[이미지]')
                                continue
                            if transcribe_images is False:
                                untranscribed += 1
                                warnings.append('이미지 내용 정리 안 함')
                                if unit_link:
                                    add_part(unit_link)
                                continue
                        stored = record['units'].get(key)
                        if stored:
                            text = stored['text']
                        elif 'text' in unit:
                            text = unit['text']
                            record['units'][key] = {'text': text}
                            save_state(output, state)
                        else:
                            kind = unit['kind']
                            profile = profiles.get(kind)
                            if not profile and unit_store is None:
                                if kind == 'image':
                                    untranscribed += 1
                                    image_configuration_required = True
                                    if path.suffix.lower() in IMAGES and image_mode == 'analyze':
                                        add_part(image_link(path, output, target))
                                    if path.suffix.lower() == '.pdf' and unit_link:
                                        add_part(unit_link)
                                failures.append('차단')
                                continue
                            try:
                                if kind == 'audio':
                                    if profile and profile.get('provider') in ('codex', 'claude'):
                                        raise providers.ConversionError('이 명령줄 연결은 오디오 직접 입력을 지원하지 않습니다.')
                                    asset = media.audio_chunk(unit['path'], unit['start'], unit['end'], folder / f'{key}.wav')
                                elif 'pdf_page' in unit:
                                    asset = rendered_page or media.pdf_image(path, unit['pdf_page'], folder)
                                else:
                                    asset = media.normalize_image(unit['path'], folder / f'{key}.png')
                                image_key = file_hash(asset) if kind == 'image' and path.suffix.lower() in ('.docx', '.xlsx') else None
                                cached_image = record.get('image_cache', {}).get(image_key) if image_key else None
                                if cached_image:
                                    record['units'][key] = cached_image
                                else:
                                    def generate_unit():
                                        nonlocal ai_calls
                                        if not profile:
                                            raise providers.ProviderRequired('제공자와 모델을 설정하세요. 완료된 구간은 보존됩니다.')
                                        ai_calls += 1
                                        result = providers.generate(asset, kind, profile)
                                        return {'text': providers.checked_text(result.get('text')), 'usage': result.get('usage', {}), 'provider': profile['provider'], 'model': profile['model']}
                                    if kind == 'image':
                                        from .image_analysis import analyze_image
                                        def count_call():
                                            nonlocal ai_calls
                                            ai_calls += 1
                                        record['units'][key], _ = analyze_image(asset, profile, image_store or unit_store, on_call=count_call)
                                    elif unit_store is not None:
                                        record['units'][key], _ = unit_store.obtain(asset, kind, generate_unit)
                                    else:
                                        record['units'][key] = generate_unit()
                                    if image_key:
                                        record.setdefault('image_cache', {})[image_key] = record['units'][key]
                                text = record['units'][key]['text']
                                save_state(output, state)
                            except (providers.ConversionError, ValueError, RuntimeError, OSError) as error:
                                if kind == 'image':
                                    untranscribed += 1
                                    if isinstance(error, providers.ProviderRequired):
                                        image_configuration_required = True
                                    else:
                                        image_errors += 1
                                    if path.suffix.lower() in IMAGES and image_mode == 'analyze' and not unit_link:
                                        unit_link = image_link(path, output, target)
                                failures.append('차단' if isinstance(error, providers.ProviderRequired) else '실패')
                                if unit_link:
                                    add_part(unit_link)
                                continue
                        text = text.replace('**이미지 속 글자**', '').replace('**이미지 설명**', '').strip()
                        if path.suffix.lower() in IMAGES and image_mode == 'analyze' and image_region is None:
                            region = image_region or record['units'].get(key, {}).get('image_region')
                            try:
                                if region is not None:
                                    cropped = crop_image_region(path, region, folder)
                                    unit_link = image_link(cropped, output, target, alt='사진 영역')
                                else:
                                    unit_link = image_link(path, output, target)
                                linked_images += 1
                            except (ValueError, OSError):
                                unit_link = image_link(path, output, target)
                                linked_images += 1
                        part = (unit_link + text + '\n') if text else unit_link
                        if part.strip():
                            add_part(part, unit.get('separator_before', '\n'))
                if path.suffix.lower() in AUDIO:
                    warnings.append('오디오 구간은 1초 겹칩니다. 경계의 반복 전사는 자동 삭제하지 않습니다. 표기 시간은 구간 기준입니다.')
                status = '부분완료' if failures and record['units'] else ('차단' if failures and all(f == '차단' for f in failures) else '실패' if failures else '확인필요' if warnings else '완료')
                if path.suffix.lower() == '.pdf':
                    rendered = []
                    for index, part in enumerate(parts):
                        if part.strip():
                            prefix = part_separators[index] if index < len(part_separators) else '\n'
                            rendered.append((prefix if rendered else '') + part.strip())
                    text = ''.join(rendered) + '\n'
                else:
                    text = '\n'.join(part.strip() for part in parts if part.strip()) + '\n'
                if previous and previous.get('signature') == signature and current.is_file() and previous.get('output_hash') == file_hash(current) and current.read_text(encoding='utf-8') == text:
                    published = current
                else:
                    published = publish_new(target, text)
                if previous and current.exists() and published != current:
                    old = str(current.relative_to(output))
                    if old not in record.setdefault('output_history', []):
                        record['output_history'].append(old)
                record.update(current_output=str(published.relative_to(output)), output_hash=file_hash(published), status=status, warnings=list(dict.fromkeys(warnings)), ai_calls=ai_calls)
                if path.suffix.lower() not in AUDIO:
                    record.update(images=images, linked_images=linked_images, untranscribed_images=untranscribed, image_configuration_required=image_configuration_required, image_errors=image_errors, image_analysis=transcribe_images)
                    if image_mode is not None:
                        record['image_mode'] = image_mode
                    if image_model_key is not None:
                        record['image_model_key'] = image_model_key
                save_state(output, state)
                result = {'file': str(path), 'output': str(published), 'status': status, 'ai_calls': ai_calls}
                if kind != 'audio':
                    result.update(images=images, linked_images=linked_images, untranscribed_images=untranscribed, image_configuration_required=image_configuration_required, image_errors=image_errors)
                    if image_mode is not None:
                        result['image_mode'] = image_mode
                if images and not ai_calls and not untranscribed:
                    result['cached'] = True
                results.append(result)
            except (Exception, KeyboardInterrupt) as error:
                if isinstance(error, KeyboardInterrupt):
                    save_state(output, state)
                    raise
                message = str(error) if isinstance(error, (ValueError, providers.ConversionError)) else f'파일 처리 실패 ({type(error).__name__}). 원본과 형식을 확인하세요.'
                failed_record = state['records'].get(relative)
                if failed_record:
                    failed_record['status'] = '실패'
                    failed_record['detail'] = message
                    save_state(output, state)
                results.append({'file': str(path), 'status': '실패', 'detail': message})
    return results
