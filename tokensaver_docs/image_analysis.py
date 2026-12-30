# SPDX-License-Identifier: MIT
# Copyright (c) 2026 winter0123 and tokensaver-docs contributors
"""Analyze one normalized image frame and reuse verified results."""
import json

from . import providers


def _parse_image_result(value):
    raw = providers.checked_text(value)
    decoder = json.JSONDecoder()
    candidates = [raw]
    if raw.startswith('```'):
        lines = raw.splitlines()
        if len(lines) >= 3 and lines[-1].strip() == '```':
            candidates.insert(0, '\n'.join(lines[1:-1]).strip())
    for candidate in candidates:
        try:
            return json.loads(candidate)
        except (ValueError, TypeError):
            pass
        start = candidate.find('{')
        if start >= 0:
            try:
                parsed, _ = decoder.raw_decode(candidate[start:])
                return parsed
            except (ValueError, TypeError):
                pass
    raise ValueError('Image model did not return a JSON object')


def analyze_image(asset, profile, store, on_call=None):
    def produce():
        if not profile:
            raise providers.ProviderRequired('이미지 내용을 정리하려면 이미지 모델을 선택하세요.')
        if on_call:
            on_call()
        result = providers.generate(asset, 'image', profile)
        try:
            parsed = _parse_image_result(result.get('text'))
            if not isinstance(parsed, dict) or not {'image_text', 'image_description'} <= set(parsed) or set(parsed) - {'image_text', 'image_description', 'image_region'}:
                raise ValueError()
            image_text, description = parsed['image_text'], parsed['image_description']
            if not all(isinstance(value, str) and len(value) <= 1_000_000
                       for value in (image_text, description)):
                raise ValueError()
            image_text, description = image_text.strip(), description.strip()
            region = parsed.get('image_region')
            if region is not None and (not isinstance(region, list) or len(region) != 4
                                       or any(not isinstance(value, (int, float)) or isinstance(value, bool)
                                              or not 0 <= value <= 1 for value in region)
                                       or region[0] >= region[2] or region[1] >= region[3]):
                raise ValueError()
            if not image_text and not description:
                raise ValueError()
        except (ValueError, KeyError, TypeError):
            raise providers.ConversionError('이미지 분석 결과에 유효한 텍스트나 설명이 없습니다. 다시 시도하세요.') from None
        sections = []
        if image_text:
            sections.append(image_text)
        if description:
            sections.append(f'**이미지 설명**\n\n{description}')
        return {'image_text': image_text, 'image_description': description, 'image_region': region,
                'text': '\n\n'.join(sections),
                'provider': profile['provider'], 'model': profile['model'], 'usage': result.get('usage', {})}

    if store is None:
        return produce(), False
    return store.obtain(asset, 'image', produce)
