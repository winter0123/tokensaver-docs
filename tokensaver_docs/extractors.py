# SPDX-License-Identifier: MIT
# Copyright (c) 2026 winter0123 and tokensaver-docs contributors
"""구조화된 파일의 텍스트를 AI 호출 없이 추출한다."""

import zipfile
import re
import posixpath
import xml.etree.ElementTree as ET
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.table import Table
from openpyxl import load_workbook
from openpyxl.utils.cell import column_index_from_string, get_column_letter
from pypdf import PdfReader

from .media import image_frames


def text_unit(key: str, title: str, text: str, warning: str = '') -> dict:
    return {'id': key, 'title': title, 'text': text, 'warning': warning}


def image_unit(key: str, title: str, source: Path) -> dict:
    return {'id': key, 'title': title, 'kind': 'image', 'path': source}


def image_units(key: str, title: str, source: Path, folder: Path):
    for number, count, frame in image_frames(source, folder):
        if count > 1:
            unit = image_unit(f'{key}-frame-{number}', f'{title} / 프레임 {number}/{count}', frame)
        else:
            unit = image_unit(key, title, frame)
        if number == 1:
            unit['original_image'] = source
        yield unit


def cell_text(cell) -> str:
    parts = []
    for block in cell.iter_inner_content():
        if isinstance(block, Table):
            parts.extend(' | '.join(cell_text(c) for c in row.cells) for row in block.rows)
        else:
            parts.append(block.text)
    return '\n'.join(parts)


def table_markdown(table: Table) -> str:
    rows = [' | '.join(cell_text(c).replace('|', '\\|').replace('\n', '<br>') for c in row.cells) for row in table.rows]
    if rows:
        rows.insert(1, ' | '.join('---' for _ in table.rows[0].cells))
    return '\n'.join(rows)


def safe_zip(path: Path) -> None:
    with zipfile.ZipFile(path) as z:
        if sum(i.file_size for i in z.infolist()) > 200 * 1024 * 1024:
            raise ValueError('문서 압축 해제 크기가 200MiB를 초과합니다.')


def embedded_images(path: Path, prefix: str, folder: Path, positions=None):
    with zipfile.ZipFile(path) as z:
        for index, info in enumerate(z.infolist()):
            if not info.filename.startswith(prefix) or info.is_dir():
                continue
            suffix = Path(info.filename).suffix.lower()
            if suffix not in ('.png', '.jpeg', '.jpg', '.webp', '.bmp', '.tiff', '.gif'):
                yield text_unit(f'asset-{index}', '내장 개체', f'{Path(info.filename).name}: 지원하지 않는 이미지 형식', '내장 개체를 원본에서 확인하세요.')
                continue
            target = folder / f'asset-{index}{suffix}'
            target.write_bytes(z.read(info))
            titles = (positions or {}).get(info.filename, [f'내장 이미지 {Path(info.filename).name}'])
            for occurrence, title in enumerate(titles):
                yield from image_units(f'asset-{index}-{occurrence}', title, target, folder)


def xlsx_image_positions(path, sheets):
    """Keep known cell anchors; absolute and unsupported drawing positions remain unplaced."""
    ns = {'s': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main',
          'xdr': 'http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing',
          'a': 'http://schemas.openxmlformats.org/drawingml/2006/main'}
    rid = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
    positions = {}
    with zipfile.ZipFile(path) as archive:
        def relationships(part):
            rels = posixpath.join(posixpath.dirname(part), '_rels', posixpath.basename(part) + '.rels')
            if rels not in archive.namelist():
                return {}
            result = {}
            try:
                entries = ET.fromstring(archive.read(rels))
            except ET.ParseError:
                return {}
            for rel in entries:
                if rel.get('TargetMode') == 'External':
                    continue
                target = rel.get('Target', '')
                target = posixpath.normpath(target.lstrip('/') if target.startswith('/') else posixpath.join(posixpath.dirname(part), target))
                if target.startswith('xl/') and target in archive.namelist():
                    result[rel.get('Id')] = target
            return result

        for title, sheet_path in sheets:
            sheet_rels = relationships(sheet_path)
            for drawing in ET.fromstring(archive.read(sheet_path)).findall('s:drawing', ns):
                part = sheet_rels.get(drawing.get(rid + 'id'))
                if not part:
                    continue
                drawing_rels = relationships(part)
                try:
                    anchors = ET.fromstring(archive.read(part))
                except ET.ParseError:
                    continue
                for anchor in anchors:
                    origin = anchor.find('xdr:from', ns)
                    if origin is None:
                        continue
                    try:
                        row = int(origin.findtext('xdr:row', namespaces=ns)) + 1
                        col = int(origin.findtext('xdr:col', namespaces=ns)) + 1
                    except (TypeError, ValueError):
                        continue
                    if not 1 <= row <= 1048576 or not 1 <= col <= 16384:
                        continue
                    coordinate = get_column_letter(col) + str(row)
                    for blip in anchor.findall('.//a:blip', ns):
                        image = drawing_rels.get(blip.get(rid + 'embed'))
                        if image:
                            positions.setdefault(image, []).append(f'시트: {title} / 이미지 {coordinate}')
    return positions


def sheet_bounds(path: Path, sheet_path: str) -> tuple[int, int]:
    max_row = max_col = 0
    with zipfile.ZipFile(path) as z, z.open(sheet_path) as stream:
        sheet_data = None
        for event, element in ET.iterparse(stream, events=('start', 'end')):
            tag = element.tag.rsplit('}', 1)[-1]
            if event == 'start':
                if tag == 'sheetData':
                    sheet_data = element
                continue
            if tag == 'row' and element.get('r'):
                max_row = max(max_row, int(element.get('r')))
            elif tag == 'c':
                match = re.fullmatch(r'([A-Z]{1,3})([1-9][0-9]*)', element.get('r', ''))
                if not match:
                    raise ValueError('셀 좌표를 확인할 수 없습니다.')
                max_col = max(max_col, column_index_from_string(match.group(1)))
                max_row = max(max_row, int(match.group(2)))
            if max_row * max(1, max_col) > 2_000_000 or max_col > 16384:
                raise ValueError('시트 영역이 너무 큽니다. 필요한 범위만 별도 저장하세요.')
            if tag in ('row', 'c'):
                element.clear()
            if tag == 'row' and sheet_data is not None:
                sheet_data.clear()
    return max_row, max_col


def word_blocks(container, prefix, folder, seen_assets):
    for index, block in enumerate(container.iter_inner_content(), 1):
        key = f'{prefix}-{index}'
        if isinstance(block, Table):
            if not any(e.tag in (qn('w:drawing'), qn('w:pict')) for e in block._element.iter()):
                yield text_unit(key, f'{prefix} 표 {index}', table_markdown(block))
            else:
                seen_cells = set()
                for row_no, row in enumerate(block.rows, 1):
                    for col_no, cell in enumerate(row.cells, 1):
                        if cell._tc in seen_cells:
                            continue
                        seen_cells.add(cell._tc)
                        yield from word_blocks(cell, f'{key}-행{row_no}-셀{col_no}', folder, seen_assets)
            continue
        text, sequence = [], 0
        style_id = getattr(getattr(block, 'style', None), 'style_id', '')
        heading = re.fullmatch(r'Heading([1-6])', style_id or '')
        heading_prefix = '#' * int(heading.group(1)) + ' ' if heading else ''
        heading_written = False
        for element in block._element.iter():
            if element.tag == qn('w:t'):
                text.append(element.text or '')
            elif element.tag in (qn('w:tab'), qn('w:br')):
                text.append('\t' if element.tag == qn('w:tab') else '\n')
            elif element.tag == qn('a:blip'):
                sequence += 1
                if ''.join(text).strip():
                    content = ''.join(text).strip()
                    if heading_prefix and not heading_written:
                        content = heading_prefix + content
                        heading_written = True
                    yield text_unit(f'{key}-text-{sequence}', f'{prefix} 문단 {index}', content)
                text = []
                rid = element.get(qn('r:embed'))
                rel = block.part.rels.get(rid) if rid else None
                if rel is None or rel.is_external:
                    yield text_unit(f'{key}-image-{sequence}', '확인 사항', '외부 또는 확인할 수 없는 이미지', '원본 이미지를 확인하세요.')
                    continue
                asset = rel.target_part
                seen_assets.add(str(asset.partname).lstrip('/'))
                suffix = Path(str(asset.partname)).suffix.lower()
                if suffix not in ('.png', '.jpeg', '.jpg', '.webp', '.bmp', '.tiff', '.tif', '.gif'):
                    yield text_unit(f'{key}-image-{sequence}', '확인 사항', '지원하지 않는 내장 이미지', '원본 이미지를 확인하세요.')
                    continue
                image = folder / f'{key}-image-{sequence}{suffix}'
                image.write_bytes(asset.blob)
                yield from image_units(f'{key}-image-{sequence}', f'{prefix} 이미지 {index}', image, folder)
            elif element.tag == qn('w:pict'):
                yield text_unit(f'{key}-legacy', '확인 사항', '구형 그림 또는 도형', '원본에서 해당 위치를 확인하세요.')
        if ''.join(text).strip():
            content = ''.join(text).strip()
            if heading_prefix and not heading_written:
                content = heading_prefix + content
                heading_written = True
            yield text_unit(f'{key}-text-end', f'{prefix} 문단 {index}', content)
        if any(e.tag == qn('w:drawing') for e in block._element.iter()) and not any(e.tag == qn('a:blip') for e in block._element.iter()):
            yield text_unit(f'{key}-drawing', '확인 사항', '해석할 수 없는 그림 또는 도형', '원본에서 해당 위치를 확인하세요.')
        if any(e.tag in (qn('w:txbxContent'), qn('w:ins'), qn('w:del')) for e in block._element.iter()):
            yield text_unit(f'{key}-unsupported', '확인 사항', '텍스트 상자 또는 변경 추적이 포함되어 있습니다.', '해당 내용의 전체 추출은 보장되지 않습니다.')


def pdf_text_origin(cm, tm) -> tuple[float, float]:
    """Return the text-matrix origin transformed into PDF page user space."""
    if tm is None or len(tm) < 6:
        raise ValueError('PDF 텍스트 좌표가 올바르지 않습니다.')
    x, y = float(tm[4]), float(tm[5])
    if cm is not None:
        if len(cm) < 6:
            raise ValueError('PDF 페이지 변환 행렬이 올바르지 않습니다.')
        # Transform the text origin through the current PDF transformation matrix.
        a, b, c, d, e, f = (float(value) for value in cm[:6])
        tx, ty = x, y
        x, y = tx * a + ty * c + e, tx * b + ty * d + f
    return x, y



def pdf_text_size(cm, tm, font_size) -> float:
    """Return the rendered font size after text and page transforms."""
    if tm is None or len(tm) < 6:
        return abs(float(font_size or 0))
    a, b, c, d = (1.0, 0.0, 0.0, 1.0)
    if cm is not None:
        if len(cm) < 6:
            return abs(float(font_size or 0))
        a, b, c, d = (float(value) for value in cm[:4])
    # The text matrix may carry scaling while Tf reports only the nominal
    # font size (some PDFs report 1). Measure its transformed vertical axis.
    vx = float(tm[2]) * a + float(tm[3]) * c
    vy = float(tm[2]) * b + float(tm[3]) * d
    return abs(float(font_size or 0)) * (vx * vx + vy * vy) ** 0.5


def pdf_markdown_blocks(text_parts):
    """Group positioned PDF text using measured line spacing and paragraph gaps."""
    if not text_parts:
        return []
    ordered = sorted(text_parts, key=lambda item: (item[0], item[1]))
    lines = []
    for y, x, value, size in ordered:
        size = max(float(size or 0), 1.0)
        tolerance = max(2.0, min(size, lines[-1][3]) * 0.25) if lines else 2.0
        if lines and abs(lines[-1][0] - y) <= tolerance:
            lines[-1][2].append((x, value))
            lines[-1][3] = max(lines[-1][3], size)
        else:
            lines.append([y, x, [(x, value)], size])
    lines = [
        {'y': line[0], 'x': min(x for x, _ in line[2]),
         'text': ' '.join(value for _, value in sorted(line[2])),
         'size': line[3]}
        for line in lines
    ]

    sizes = sorted(line['size'] for line in lines if line['size'] > 0)
    median_size = sizes[(len(sizes) - 1) // 2]

    # Estimate normal line spacing from the tighter gaps on this page.
    # A page with only two text lines may have no reliable line-spacing
    # sample: cap the estimate relative to font size so a large paragraph
    # gap is not mistaken for ordinary line spacing.
    gaps = [
        lines[index]['y'] - lines[index - 1]['y']
        for index in range(1, len(lines))
        if lines[index]['y'] > lines[index - 1]['y']
    ]
    line_spacing = min(gaps) if gaps else 0.0
    line_spacing = min(line_spacing, median_size * 1.5)
    paragraph_gap = max(median_size * 1.6, line_spacing * 1.5)
    blocks, paragraph = [], []
    next_separator = ''

    def flush():
        nonlocal next_separator
        if paragraph:
            first = paragraph[0]
            blocks.append((first['y'], first['x'], ' '.join(line['text'] for line in paragraph), next_separator))
            paragraph.clear()
            next_separator = '\n'

    for index, line in enumerate(lines):
        value = line['text'].strip()
        numbered = re.match(r'^(\d+(?:\.\d+)*)(?:[.)])?\s+\S', value)
        prominent = line['size'] >= median_size * 1.2 and line['size'] >= median_size + 1.5
        gap = line['y'] - lines[index - 1]['y'] if index else 0.0
        separated = bool(index and gap > paragraph_gap)
        if prominent:
            flush()
            level = min(6, numbered.group(1).count('.') + 1) if numbered else (1 if line['size'] >= median_size * 1.5 else 2)
            blocks.append((line['y'], line['x'], '#' * level + ' ' + value, '\n\n' if separated and blocks else next_separator))
            next_separator = '\n'
            continue
        if paragraph and separated:
            flush()
            next_separator = '\n\n'
        if paragraph and paragraph[-1]['text'].endswith('-'):
            paragraph[-1]['text'] = paragraph[-1]['text'][:-1] + value
            continue
        paragraph.append(line)
    flush()
    return blocks

def extract(path: Path, folder: Path, vision_pages: set[int] | None = None, *, embedded_pdf_images=False):
    suffix = path.suffix.lower()
    if suffix == '.pdf':
        reader = PdfReader(path)
        if reader.is_encrypted:
            raise ValueError('암호화된 PDF입니다. 암호를 해제한 사본을 사용하세요.')
        if vision_pages and (min(vision_pages) < 1 or max(vision_pages) > len(reader.pages)):
            raise ValueError('PDF 페이지 범위가 잘못되었습니다.')
        pdfium = None
        pdf_document = None
        if embedded_pdf_images:
            import pypdfium2 as pdfium
            pdf_document = pdfium.PdfDocument(str(path))
            if len(pdf_document) != len(reader.pages):
                pdf_document.close()
                raise ValueError('PDF 페이지 정보를 일치시키지 못했습니다.')
        try:
            for n, page in enumerate(reader.pages, 1):
                text_parts = []
                def collect_text(fragment, cm, tm, font_dict, font_size):
                    value = fragment.strip()
                    if value:
                        try:
                            x, y = pdf_text_origin(cm, tm)
                        except (TypeError, ValueError, IndexError):
                            # Keep text extraction independent from malformed optional
                            # position metadata; use the text matrix only as a fallback.
                            try:
                                x, y = pdf_text_origin(None, tm)
                            except (TypeError, ValueError, IndexError):
                                x, y = 0.0, 0.0
                        text_parts.append((float(page.mediabox.height) - y, x, value, pdf_text_size(cm, tm, font_size)))
                text = page.extract_text(visitor_text=collect_text) if embedded_pdf_images else (page.extract_text() or '')
                if not embedded_pdf_images:
                    text_parts = [(0.0, 0.0, text)] if text.strip() else []
                contents = page.get_contents()
                operators = {op for _, op in contents.operations} if contents is not None else set()
                has_images = bool(len(page.images))
                has_visuals = has_images or bool(operators & {b'S', b's', b'f', b'F', b'f*', b'B', b'B*', b'b', b'b*', b'Do', b'sh', b'INLINE IMAGE'})
                has_unreadable_text = not text.strip() and bool(operators & {b'Tj', b'TJ', b"'", b'"'})
                if n in (vision_pages or set()) or (not text.strip() and (has_visuals or has_unreadable_text)):
                    yield {'id': f'page-{n}', 'title': f'페이지 {n}', 'kind': 'image', 'pdf_page': n, 'path': path}
                    continue
                if embedded_pdf_images and n not in (vision_pages or set()):
                    pdf_page = pdf_document[n - 1]
                    try:
                        image_objects = list(pdf_page.get_objects(filter=[pdfium.raw.FPDF_PAGEOBJ_IMAGE]))
                        positioned = []
                        page_height = float(page.mediabox.height)
                        for index, image_object in enumerate(image_objects, 1):
                            left, bottom, right, top = image_object.get_bounds()
                            prefix = folder / f'page-{n}-image-{index}'
                            image_object.extract(str(prefix))
                            candidates = sorted(folder.glob(prefix.name + '.*'))
                            if candidates:
                                positioned.append((max(0.0, page_height - float(top)), float(left), index, candidates[0]))
                        compact_text = pdf_markdown_blocks(text_parts)
                        events = [(y, x, 0, i, value, separator) for i, (y, x, value, separator) in enumerate(compact_text)]
                        events.extend((y, x, 1, i, image_path, '\n') for y, x, i, image_path in positioned)
                        if not events and not text.strip():
                            yield text_unit(f'page-{n}', f'페이지 {n}', '(빈 페이지)')
                        for _, _, kind, index, value, separator in sorted(events):
                            if kind == 0:
                                yield {**text_unit(f'page-{n}-text-{index + 1}', f'페이지 {n}', value), 'separator_before': separator}
                            else:
                                yield {'id': f'page-{n}-image-{index}', 'title': f'페이지 {n} 이미지 {index}',
                                       'kind': 'image', 'path': value, 'pdf_embedded_image': True}
                    finally:
                        pdf_page.close()
                    continue
                warning = '이 페이지의 그림·표 배치는 직접 추출만으로 확인되지 않았습니다. --vision-pages로 확인하세요.' if has_visuals else ''
                yield text_unit(f'page-{n}', f'페이지 {n}', text.strip() or '(빈 페이지)', warning)
        finally:
            if pdf_document is not None:
                pdf_document.close()
    elif suffix == '.docx':
        safe_zip(path)
        doc = Document(path)
        seen_assets = set()
        yield from word_blocks(doc, '본문', folder, seen_assets)
        for i, section in enumerate(doc.sections, 1):
            for title, area in [('머리글', section.header), ('바닥글', section.footer)]:
                yield from word_blocks(area, f'{title}-{i}', folder, seen_assets)
        with zipfile.ZipFile(path) as z:
            xml = z.read('word/document.xml')
            if any(tag in xml for tag in (b'txbxContent', b'<w:ins', b'<w:del')):
                yield text_unit('unsupported', '확인 사항', '텍스트 상자 또는 변경 추적이 포함되어 있습니다.', '해당 내용의 전체 추출은 보장되지 않습니다.')
            missing = [n for n in z.namelist() if n.startswith('word/media/') and not n.endswith('/') and n not in seen_assets]
            if missing:
                yield text_unit('unplaced-media', '확인 사항', '위치를 확인하지 못한 내장 이미지: ' + ', '.join(Path(n).name for n in missing), '원본에서 이미지를 확인하세요.')
    elif suffix == '.xlsx':
        safe_zip(path)
        formulas = load_workbook(path, read_only=True, data_only=False)
        values = load_workbook(path, read_only=True, data_only=True)
        image_positions = xlsx_image_positions(path, [(sheet.title, sheet._worksheet_path) for sheet in formulas.worksheets])
        try:
            for i, sheet in enumerate(formulas.worksheets):
                max_row, max_col = sheet_bounds(path, sheet._worksheet_path)
                lines = []
                sheet.reset_dimensions()
                value_sheet = values[sheet.title]
                value_sheet.reset_dimensions()
                rows = sheet.iter_rows(max_row=max_row, max_col=max_col) if max_row and max_col else ()
                cached_rows = value_sheet.iter_rows(max_row=max_row, max_col=max_col) if max_row and max_col else ()
                for row, cached in zip(rows, cached_rows):
                    cells = []
                    for cell, cached_cell in zip(row, cached):
                        value = cell.value
                        if cell.data_type == 'f':
                            formula = str(cell.value)
                            if cached_cell.value is None:
                                value = f'{formula} (계산값 없음)'
                            else:
                                value = f'{cached_cell.value} (수식: {formula})'
                        text = '' if value is None else str(value)
                        cells.append(text.replace('|', '\\|').replace('\r\n', '<br>').replace('\r', '<br>').replace('\n', '<br>'))
                    if not any(cells):
                        continue
                    line = '| ' + ' | '.join(cells) + ' |'
                    if not lines:
                        lines.extend([line, '| ' + ' | '.join('---' for _ in cells) + ' |'])
                    else:
                        lines.append(line)
                label = f'## {sheet.title}' + (' (숨김)' if sheet.sheet_state != 'visible' else '')
                yield text_unit(f'sheet-{i}', label, label + '\n\n' + '\n'.join(lines))
        finally:
            formulas.close()
            values.close()
        with zipfile.ZipFile(path) as z:
            if any(n.startswith(('xl/charts/', 'xl/drawings/')) for n in z.namelist()):
                yield text_unit('drawings', '확인 사항', '차트·그림 또는 도형이 포함되어 있습니다.', '차트와 도형의 배치·의미는 원본에서 확인하세요.')
        yield from embedded_images(path, 'xl/media/', folder, image_positions)
    else:
        raise ValueError('지원하지 않는 문서 형식입니다.')
