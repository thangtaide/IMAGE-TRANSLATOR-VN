"""Synthetic fixtures for small-region tolerance and speech-panel expansion limits.

No OCR inference, translation provider or private artwork is used.
"""
import numpy as np
import pytest
from PIL import Image, ImageDraw

from core.imaging import TextLayoutError, TextRenderer, erase_text, is_tolerated_region
from core.types import OCRResult, Options

LONG = 'Ta không thể để hắn chạy thoát được nữa đâu, nghe chưa.'


def region(box, text='字字字字字'):
    x0, y0, x1, y1 = box
    return OCRResult(text, [[x0, y0], [x1, y0], [x1, y1], [x0, y1]], .99, 'zh')


def artwork(size=(800, 1200)):
    rng = np.random.default_rng(1)
    noise = rng.integers(60, 170, (size[1]//8, size[0]//8, 3), dtype=np.uint8)
    return Image.fromarray(noise).resize(size)


def test_expanded_panel_stops_before_neighbouring_bubble():
    image = artwork()
    draw = ImageDraw.Draw(image)
    draw.ellipse((300, 300, 420, 360), fill='white', outline='black', width=3)
    draw.ellipse((425, 300, 545, 360), fill='white', outline='black', width=3)
    renderer = TextRenderer(Options(font_min=12))
    plans = renderer.plan_layout(image.size, [region((330, 320, 390, 340)), region((455, 320, 515, 340), '好')],
                                 [LONG, 'Được.'], image=image)
    expanded = next(p for p in plans if p['region_indices'] == [0])
    assert expanded['layout_strategy'] == 'speech-panel-expanded-wrap'
    assert expanded['box'][2] <= 425  # the neighbouring bubble starts at x=425


def test_expanded_panel_moves_away_from_preserved_numbers():
    image = artwork()
    ImageDraw.Draw(image).ellipse((300, 300, 420, 360), fill='white', outline='black', width=3)
    protected = region((405, 355, 440, 372), '100')
    renderer = TextRenderer(Options(font_min=12))
    plans = renderer.plan_layout(image.size, [region((330, 320, 390, 340))], [LONG], image=image,
                                 protected_regions=[protected])
    assert plans[0]['layout_strategy'] == 'speech-panel-expanded-wrap'
    assert not renderer._intersects(plans[0]['paint_box'], protected.box)


def test_small_region_without_room_keeps_source_pixels_and_page_renders():
    source = Image.new('RGB', (400, 200), (90, 120, 150))
    draw = ImageDraw.Draw(source)
    draw.rectangle((20, 20, 200, 60), fill='white')
    draw.rectangle((300, 150, 330, 162), fill=(250, 250, 250))
    dialogue = region((20, 20, 200, 60), '你知道我等这一天等了多久')
    label = region((300, 150, 330, 162), '水印')
    assert is_tolerated_region(label, source.size) and not is_tolerated_region(dialogue, source.size)
    erased = source.copy()
    ImageDraw.Draw(erased).rectangle((290, 140, 340, 172), fill='black')  # stands in for inpainting
    renderer = TextRenderer(Options(font_min=40, font_max=40))
    output = renderer.render(erased, [dialogue, label], ['Xin chào', 'Một nhãn rất dài không thể nào vừa'],
                             source_image=source)
    assert renderer.skipped_regions == [1]
    assert [p['region_indices'] for p in renderer.last_layout] == [[0]]
    assert np.array_equal(np.array(output)[140:173, 290:341], np.array(source)[140:173, 290:341])


def test_long_dialogue_without_room_still_fails_the_page():
    source = Image.new('RGB', (200, 60), 'white')
    dialogue = region((0, 0, 200, 60), '你知道我等这一天等了多久')
    renderer = TextRenderer(Options(font_min=40, font_max=40))
    with pytest.raises(TextLayoutError):
        renderer.render(source.copy(), [dialogue], ['Ta không thể để hắn chạy thoát được nữa đâu'],
                        source_image=source)


def test_all_regions_tolerated_keeps_whole_page_fallback():
    source = Image.new('RGB', (200, 60), 'white')
    renderer = TextRenderer(Options(font_min=40, font_max=40))
    with pytest.raises(TextLayoutError):
        renderer.render(source.copy(), [region((0, 0, 200, 60), '水印')], ['Một nhãn rất dài không thể nào vừa'],
                        source_image=source)


def test_without_source_image_behaviour_is_unchanged():
    source = Image.new('RGB', (200, 60), 'white')
    renderer = TextRenderer(Options(font_min=40, font_max=40))
    with pytest.raises(TextLayoutError):
        renderer.render(source, [region((0, 0, 200, 60), '水印')], ['Một nhãn rất dài không thể nào vừa'])
    assert renderer.skipped_regions == []


def test_bubble_cleanup_never_paints_outside_round_bubble():
    image = artwork((800, 600))
    box = (300, 200, 500, 300)
    ImageDraw.Draw(image).ellipse(box, fill='white', outline='black', width=4)
    draw = ImageDraw.Draw(image)
    for x in range(344, 456, 22):  # glyphs well inside the bubble
        draw.rectangle((x, 236, x+14, 250), fill='black')
    # A generous OCR box: its corners (plus cleanup padding) lie outside the ellipse.
    ocr = region((308, 214, 492, 268), '你知道我等这一天')
    inside = Image.new('L', image.size, 0)
    ImageDraw.Draw(inside).ellipse(box, fill=255, outline=255, width=4)
    erased = erase_text(image, [ocr], Options())
    changed = np.abs(np.array(erased).astype(int)-np.array(image).astype(int)).max(axis=2) > 40
    assert not np.any(changed & (np.array(inside) == 0))
    assert np.array(erased.convert('L'))[236:251, 344:456].min() > 200  # glyphs removed


def test_panel_prefers_readable_expansion_over_tiny_type():
    image = artwork()
    ImageDraw.Draw(image).ellipse((300, 300, 420, 360), fill='white', outline='black', width=3)
    long_text = 'Ta không thể để hắn chạy thoát được nữa đâu.'
    renderer = TextRenderer(Options(font_min=8))
    plans = renderer.plan_layout(image.size, [region((330, 320, 390, 340))], [long_text], image=image)
    assert plans[0]['layout_strategy'] == 'speech-panel-expanded-wrap'
    assert plans[0]['font_size'] >= 12


def test_sparse_bands_split_symmetrically_at_midpoint_within_8px_per_box():
    image = artwork((1280, 1557))
    ImageDraw.Draw(image).ellipse((832, 20, 1265, 867), fill='white', outline='black', width=4)
    # 13px vertical overlap (242..255): neither box can move 14px alone, but midpoint moves 7px each.
    top_band = region((920, 164, 1167, 255), '这韵你')
    vertical_col = region((925, 242, 1006, 569), '么多打击')
    renderer = TextRenderer(Options(font_min=8))
    plans = renderer.plan_layout(image.size, [top_band, vertical_col],
                                 ['Đả kích lớn thế này', 'đối với con bé'], image=image, source_image=image)
    assert len(plans) == 2
    assert not renderer._intersects(plans[0]['paint_box'], plans[1]['paint_box'])


def test_speech_bubble_decouples_from_corner_watermark_using_source_bubble():
    source = artwork((1280, 1557))
    ImageDraw.Draw(source).ellipse((690, 872, 1146, 1554), fill='white', outline='black', width=4)
    # Simulate inpainting erasing the corner outline so `erased` connects bubble to outside light area.
    erased = source.copy()
    ImageDraw.Draw(erased).rectangle((1060, 1485, 1280, 1557), fill='white')
    col_a = region((948, 929, 1021, 1544), '时跪在门口等主人回')
    col_b = region((1013, 925, 1102, 1546), '在主人临回家前的半小')
    corner_mark = region((1064, 1490, 1274, 1547), 'nn!:')
    renderer = TextRenderer(Options(font_min=8))
    rendered = renderer.render(
        erased,
        [col_a, col_b, corner_mark],
        ['quỳ ở cửa, đợi chủ nhân về', 'Nửa tiếng trước khi chủ nhân về nhà', 'nn!:'],
        source_image=source,
    )
    assert rendered.size == source.size
    assert renderer.skipped_regions == []
    assert len(renderer.last_layout) == 2


def test_panel_vertical_cushion_does_not_intrude_into_adjacent_preserved_symbol():
    image = artwork((1280, 1557))
    ImageDraw.Draw(image).ellipse((44, 152, 375, 590), fill='white', outline='black', width=4)
    speech = region((138, 198, 209, 526), '明白＇主人')
    symbol = region((160, 527, 187, 556), '2')
    renderer = TextRenderer(Options(font_min=6))
    plans = renderer.plan_layout(image.size, [speech], ['Đã rõ, thưa chủ nhân'],
                                 image=image, protected_regions=[symbol], source_image=image)
    assert len(plans) == 1
    assert not renderer._intersects(plans[0]['paint_box'], symbol.box)
