# SPDX-License-Identifier: MIT
# Copyright (c) 2026 winter0123 and tokensaver-docs contributors
"""Prepare documents once and return bounded original evidence, never a generated summary."""
import json
import os
import re
from pathlib import Path
from .engine import convert, discover
from .shared_cache import cache_root
from .storage import digest, file_hash, load_profiles, load_state

QUERY_STOP_WORDS = frozenset({
    'a', 'an', 'and', 'are', 'as', 'at', 'by', 'cite', 'do', 'does', 'for', 'from',
    'give', 'how', 'in', 'include', 'is', 'it', 'me', 'of', 'on', 'or', 'please',
    'show', 'source', 'tell', 'the', 'to', 'use', 'using', 'was', 'were', 'what',
    'when', 'where', 'which', 'who', 'why', 'with',
})


def serialize_context(result):
    return json.dumps(result, ensure_ascii=False, separators=(',', ':'))


def document_context(source, query, output, *, max_tokens=None, max_chars=6000, use_configured_providers=False, project=None, reader_runtime=None, reader_model=None):
    source, output = Path(source), Path(output)
    if source.is_symlink():
        raise ValueError('입력 심볼릭 링크는 따라가지 않습니다.')
    records = []
    if project is not None and not use_configured_providers:
        from .knowledge import document_archive_records
        try:
            records = document_archive_records(project, source)
        except (OSError, ValueError):
            if not source.is_file():
                raise
    if not records:
        records = document_records(source, output, use_configured_providers)
    result = context_records(records, query, max_tokens=max_tokens, max_chars=max_chars)
    if is_broad_summary(query):
        return result
    from .reader import select_evidence
    selected = select_evidence(result, query, runtime=reader_runtime, model=reader_model)
    if selected is result:
        return result
    payload = serialize_context(selected)
    if len(payload) > max_chars:
        return result
    if max_tokens is not None:
        from .cli import token_encoder
        if len(token_encoder('cl100k_base').encode(payload, disallowed_special=())) > max_tokens:
            return result
    return selected


def document_records(source, output, use_configured_providers):
    if source.suffix.lower() == '.md' and source.is_file():
        records = [{'file':str(source), 'output':str(source), 'status':'완료'}]
    else:
        if source.exists():
            # Recheck each source in its last selected image mode, including linked HTML images.
            root = source.resolve() if source.is_dir() else source.resolve().parent
            state = load_state(output)
            source_state = load_state(root)
            profiles = load_profiles() if use_configured_providers else {}
            if use_configured_providers:
                from .model_setup import load_model_selection
                selected = load_model_selection(legacy_profiles=profiles)
                if selected:
                    profiles = {**profiles, 'image': selected}
            records = []
            for path in discover(source, output):
                path = path.resolve()
                html_source = path.suffix.lower() in ('.html', '.htm')
                key = str(path.relative_to(root)) + '.md'
                record_root = root if html_source else output.resolve()
                previous = source_state['records'].get(key, {}) if html_source else state['records'].get(key, {})
                if html_source and not previous:
                    previous = state['records'].get(key, {})
                    if previous:
                        record_root = output.resolve()
                if previous.get('source') == str(path) and previous.get('current_output'):
                    current = record_root / previous['current_output']
                    if current.is_symlink() or not current.resolve().is_relative_to(record_root.resolve()):
                        records.append({'file': str(path), 'status': '충돌', 'detail': '기존 결과 경로를 확인하세요.'})
                        continue
                    if current.is_file() and (not previous.get('output_hash') or file_hash(current) != previous['output_hash']):
                        records.append({'file': str(path), 'status': '충돌', 'detail': f'기존 MD가 편집되어 자동 검색을 중단했습니다. 편집 결과를 확인하세요: {current}'})
                        continue
                if previous.get('source') == str(path) and previous.get('image_mode') in ('analyze', 'preserve', 'placeholder', 'save-path'):
                    model_key = previous.get('image_model_key')
                    if use_configured_providers and previous['image_mode'] == 'analyze' and profiles.get('image'):
                        model_key = digest(json.dumps(profiles['image'], sort_keys=True).encode())
                    records.extend(convert(path, output, profiles=profiles, cache_dir=cache_root(), image_mode=previous['image_mode'], image_model_key=model_key, source_root=root, html_output_to_source=record_root == root if html_source else True))
                else:
                    mode = use_configured_providers or (previous.get('image_analysis') is True and previous.get('source') == str(path))
                    records.extend(convert(path, output, profiles=profiles, cache_dir=cache_root(), transcribe_images=mode, source_root=root, html_output_to_source=record_root == root if html_source else True))
        else:
            records = convert(source, output, profiles=load_profiles() if use_configured_providers else {}, cache_dir=cache_root(), transcribe_images=use_configured_providers)
        if source.is_dir():
            records += [{'file': str(path), 'output': str(path), 'status': '완료'}
                        for path in discover(source, output, include_markdown=True)
                        if path.suffix.lower() == '.md']
    yield from records


def context_records(records, query, *, max_tokens=None, max_chars=6000, serializer=serialize_context, clip_long_lines=False):
    if not query.strip():
        raise ValueError('검색어가 비어 있습니다.')
    if max_chars < 1 or (max_tokens is not None and max_tokens < 1):
        raise ValueError('출력 예산은 1 이상이어야 합니다.')
    encoder = None
    if max_tokens is not None:
        from .cli import token_encoder
        encoder = token_encoder('cl100k_base')
    def fits(value):
        text = serializer(value)
        return len(text) <= max_chars and (encoder is None or len(encoder.encode(text, disallowed_special=())) <= max_tokens)
    if is_broad_summary(query):
        return summary_context(records, max_chars=max_chars, fits=fits)
    result = {'status':'ready', 'sources':[], 'excerpts':[], 'pending':[], 'truncated':False, 'next':None}
    if not fits(result):
        raise ValueError('상태 정보도 담을 수 없는 예산입니다. 예산을 늘려 주세요.')
    candidates=[]
    single_document = None
    document_count = 0
    pending_records=[]
    words=[word for word in re.findall(r'[^\W_]+', query.casefold()) if word not in QUERY_STOP_WORDS]
    for record in records:
        path=record.get('output')
        source_terms = set(re.findall(r'[^\W_]+', record.get('label', '').casefold()))
        title_score = len(set(words) & source_terms)
        if record['status'] not in ('완료','확인필요') or record.get('untranscribed_images', 0):
            result['status']='partial'
            pending={'source':record['file'], 'status':record['status']}
            if record.get('detail'):
                pending['detail'] = record['detail']
            pending_records.append(pending)
        if not path or record['status'] not in ('완료', '확인필요', '부분완료'):
            continue
        lines=Path(path).read_text(encoding='utf-8').splitlines()
        document_count += 1
        if document_count == 1:
            single_document = (record, lines)
        # Heading sections keep nearby exceptions with the rule; very long sections need follow-up reads.
        starts=[i for i,line in enumerate(lines) if line.startswith('#') and line.lstrip('#').startswith(' ')]
        starts=sorted(set([0,*starts,len(lines)]))
        for section,(begin,end) in enumerate(zip(starts,starts[1:])):
            text='\n'.join(lines[begin:end]).strip()
            folded=text.casefold()
            score=sum(word in folded for word in words)
            if score:
                if title_score >= 2:
                    score += 2 * title_score
                if lines[begin].startswith('## 본문'):
                    end=starts[min(section+3,len(starts)-1)]
                anchor=max(range(begin,end), key=lambda i:sum(word in lines[i].casefold() for word in words))
                candidates.append((score,record.get('display_path', str(path)),begin,end,anchor,lines,record['status']))
    continuation = None
    for score,path,begin,end,anchor,lines,status in sorted(candidates,key=lambda item:-item[0]):
        previous_continuation = continuation
        original_begin = begin
        context_end=min(anchor+3,end)
        probe={**result, 'sources':list(dict.fromkeys([*result['sources'],path])),
               'excerpts':[*result['excerpts'], {'file':path,'start_line':begin+1,'end_line':context_end,
                           'status':status,'text':'\n'.join(lines[begin:context_end])}],
               'truncated':True, 'next':continuation or {'file':path,'start_line':context_end+1}}
        if anchor > begin and not fits(probe):
            begin=max(begin,anchor-2)
            while begin < anchor:
                probe['excerpts'][-1].update(start_line=begin+1, text='\n'.join(lines[begin:context_end]))
                if fits(probe):
                    break
                begin+=1
            if begin > original_begin and continuation is None:
                continuation = {'file':path,'start_line':original_begin+1}
        excerpt={'file':path,'start_line':begin+1,'end_line':begin,'status':status,'text':''}
        if path not in result['sources']:
            result['sources'].append(path)
        result['excerpts'].append(excerpt)
        accepted=[]
        for i in range(begin,end):
            excerpt.update(text='\n'.join([*accepted,lines[i]]),end_line=i+1)
            # Reserve continuation metadata before measuring the complete response.
            result['next'] = continuation or {'file':path,'start_line':i+2}
            result['truncated']=True
            if not fits(result):
                excerpt.update(text='\n'.join(accepted),end_line=i)
                if continuation is None:
                    continuation = {'file':path,'start_line':i+1}
                break
            accepted.append(lines[i])
        if begin + len(accepted) <= anchor:
            line = lines[anchor]
            if clip_long_lines and anchor == begin + len(accepted):
                match = next((m for m in (re.search(re.escape(word), line, re.I) for word in words) if m), None)
                if match:
                    for radius in (180, 96, 48, 24):
                        left = max(0, match.start() - radius)
                        right = min(len(line), match.end() + radius)
                        if left == 0 and right == len(line):
                            continue
                        excerpt.update(start_line=anchor+1, end_line=anchor+1, text=line[left:right], clipped=True)
                        if fits(result):
                            break
                    else:
                        match = None
                    if match:
                        continue
            result['excerpts'].pop()
            if not any(e['file']==path for e in result['excerpts']):result['sources'].remove(path)
            continuation = previous_continuation or {'file':path,'start_line':original_begin+1}
    result['truncated'] = bool(pending_records) or continuation is not None
    result['next'] = continuation
    for pending in pending_records:
        result['pending'].append(pending)
        if not fits(result):
            result['pending'].pop()
            break
    with_count = {**result, 'pending_count': len(pending_records)}
    if len(result['pending']) < len(pending_records) and fits(with_count):
        result = with_count
    if not result['excerpts'] and result['status']=='ready':
        result['status']='budget_exceeded' if candidates else 'no_match'
    if result['status'] == 'no_match':
        with_hint = {**result, 'hint': 'No literal terms matched. If retrying, use short keywords in the document language. If unknown, include English equivalents, for example: 환불 refund.'}
        if fits(with_hint):
            result = with_hint
    if document_count == 1 and result['status'] == 'ready' and result['excerpts'] and not pending_records:
        record, lines = single_document
        path = record.get('display_path', str(record['output']))
        whole = {**result, 'sources': [path], 'truncated': False, 'next': None,
                 'excerpts': [{'file': path, 'start_line': 1, 'end_line': len(lines),
                               'status': record['status'], 'text': '\n'.join(lines)}]}
        if fits(whole):
            current, complete = serializer(result), serializer(whole)
            size = len if encoder is None else lambda value: len(encoder.encode(value, disallowed_special=()))
            if size(complete) < size(current):
                result = whole
    if result['next'] is not None and not fits(result):
        # A long path in a later omitted result must not displace evidence that fits.
        result['next'] = None
    if not fits(result):
        # Metadata truncation is explicit, never silently exceed the requested budget.
        result={'status':result['status'],'sources':[],'excerpts':[],'pending':[],'truncated':True,'next':None}
        if not fits(result):raise ValueError('출력 예산을 늘려 주세요.')
    return result


def is_broad_summary(query):
    return bool(re.search(
        r'\b(?:whole|entire|complete|full|all)\s+(?:the\s+)?(?:document|file|report)\b|'
        r'\b(?:summary|overview)\s+of\s+(?:the\s+)?(?:document|file|report)\b|'
        r'\b(?:summari[sz](?:e|ing))\s+(?:the\s+)?(?:whole|entire|complete|full)\b|'
        r'전체\s*(?:문서\s*)?(?:요약|정리)|문서\s*전체|전체적으로\s*(?:요약|정리)', query, re.I))


def summary_context(records, *, max_chars, fits):
    """Return one cited excerpt per section so broad summaries cover the source."""
    records = list(records)
    result = {'status':'ready', 'sources':[], 'excerpts':[], 'pending':[], 'truncated':False, 'next':None}
    sections = []
    omitted_pending = False
    paths = [Path(record.get('file') or record['output']).resolve()
             for record in records if record.get('output') and not record.get('display_path')]
    try:
        common_root = Path(os.path.commonpath([str(path.parent) for path in paths])) if paths else None
    except ValueError:
        common_root = None

    def source_label(record, path):
        if record.get('display_path'):
            return record['display_path']
        source = Path(record.get('file') or path)
        try:
            resolved = source.resolve()
            if common_root is not None and resolved.is_relative_to(common_root):
                relative = resolved.relative_to(common_root)
                if common_root != Path(common_root.anchor) or len(paths) == 1:
                    return relative.as_posix()
            return Path(*resolved.parts[-2:]).as_posix()
        except (OSError, ValueError):
            return source.name

    for record in records:
        if record['status'] not in ('완료','확인필요') or record.get('untranscribed_images', 0):
            pending = {'source':record['file'], 'status':record['status']}
            if record.get('detail'):
                pending['detail'] = record['detail']
            candidate = {**result,'status':'partial','pending':[*result['pending'],pending]}
            if fits(candidate):
                result = candidate
            else:
                result['status'] = 'partial'
                omitted_pending = True
        path = record.get('output')
        if not path or record['status'] not in ('완료','확인필요','부분완료'):
            continue
        lines = Path(path).read_text(encoding='utf-8').splitlines()
        headings = [i for i,line in enumerate(lines) if line.startswith('#') and line.lstrip('#').startswith(' ')]
        starts = sorted(set([0, *headings, len(lines)]))
        if len(starts) <= 2:
            starts = [0, *(i + 1 for i,line in enumerate(lines) if not line.strip() and i + 1 < len(lines)), len(lines)]
        display = source_label(record, path)
        for begin,end in zip(starts, starts[1:]):
            line = next((i for i in range(begin, end) if lines[i].strip()), None)
            if line is None:
                continue
            heading = next((i for i in range(begin, line + 1) if lines[i].startswith('#')), None)
            content = [i for i in range(heading + 1, end) if lines[i].strip() and not lines[i].startswith('#')][:2] if heading is not None else []
            start = heading if heading is not None else line
            finish = content[-1] if content else line
            text = '\n'.join(lines[start:finish + 1]).strip()
            clipped = len(text) > 360
            if clipped:
                text = text[:360].rstrip()
            remaining = next((i for i in range(finish + 1, end) if lines[i].strip()), None)
            sections.append({'file':display, 'start_line':start + 1, 'end_line':finish + 1,
                             'status':record['status'], 'text':text,
                             'continuation_line':finish + 1 if clipped else remaining + 1 if remaining is not None else None})
    # Interleave documents so a large first source cannot consume the whole budget.
    grouped = {}
    for section in sections:
        grouped.setdefault(section['file'], []).append(section)
    ordered = []
    while any(grouped.values()):
        for group in grouped.values():
            if group:
                ordered.append(group.pop(0))
    first_omitted = next(({'file':item['file'],'start_line':item['continuation_line']} for item in ordered
                          if item['continuation_line'] is not None), None)
    for index, excerpt in enumerate(ordered):
        path = excerpt['file']
        excerpt = {key:value for key,value in excerpt.items() if key != 'continuation_line'}
        next_item = first_omitted or ({'file':ordered[index + 1]['file'],'start_line':ordered[index + 1]['start_line']}
                                      if index + 1 < len(ordered) else None)
        probe = {**result, 'sources':list(dict.fromkeys([*result['sources'], path])),
                 'excerpts':[*result['excerpts'], excerpt], 'truncated':next_item is not None or index + 1 < len(ordered),
                 'next':next_item}
        if not fits(probe):
            result['truncated'] = True
            result['next'] = {'file':path, 'start_line':excerpt['start_line']}
            if not result['excerpts']:
                result['status'] = 'budget_exceeded'
            break
        result = probe
    result['truncated'] |= bool(result['pending']) or omitted_pending or len(result['excerpts']) < len(ordered)
    if result['excerpts']:
        if fits(result):
            return result
        result['next'] = None
        compact = {'status':result['status'], 'truncated':True}
        if fits(compact):
            return compact
        raise ValueError('출력 예산을 늘려 주세요.')
    if result['pending']:
        if fits(result):
            return result
    if ordered:
        exceeded = {'status':'budget_exceeded','sources':[],'excerpts':[],'pending':result['pending'], 'truncated':True,
                    'next':result['next'] or {'file':ordered[0]['file'],'start_line':ordered[0]['start_line']}}
        if fits(exceeded):
            return exceeded
        exceeded = {'status':'budget_exceeded','truncated':True}
        if fits(exceeded):
            return exceeded
        raise ValueError('출력 예산을 늘려 주세요.')
    empty = {'status':'no_match','sources':[],'excerpts':[],'pending':result['pending'], 'truncated':omitted_pending,'next':None}
    if fits(empty):
        return empty
    compact = {'status':result['status'], 'truncated':True}
    if fits(compact):
        return compact
    raise ValueError('출력 예산을 늘려 주세요.')
