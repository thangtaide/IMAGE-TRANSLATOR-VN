import numpy as np
from PIL import Image, ImageDraw, ImageFont

from core.imaging import (TextRenderer, _associate_flat_light_bubbles,
                          _flat_light_bubble_bounds, default_font, erase_text)
from core.types import OCRResult, Options


def _region(text, box):
    x0, y0, x1, y1 = box
    return OCRResult(text, [[x0, y0], [x1, y0], [x1, y1], [x0, y1]], .99, 'zh')


def test_flat_white_bubble_cleanup_and_translation_stay_inside():
    image = Image.new('RGB', (600, 400), '#26303b')
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((20, 12, 240, 128), radius=16, fill='white', outline='#111111', width=2)
    font = ImageFont.truetype(str(default_font()), 13)
    draw.text((45, 25), '原始对话第一行', font=font, fill='#111111')
    draw.text((45, 76), '原始对话第二行内容', font=font, fill='#111111')
    regions = [_region('原始对话第一行', (43, 24, 162, 43)),
               _region('原始对话第二行内容', (43, 75, 188, 94))]
    options = Options(erase_mode='white', foreground='black', font_min=8, font_max=24,
                      stroke=1, mask_expand=1)

    erased = erase_text(image, regions, options)
    for region in regions:
        x0, y0, x1, y1 = region.box
        assert np.all(np.asarray(erased)[y0:y1, x0:x1] == 255)
    # The cleanup must not overwrite the speech-panel outline or outside art.
    assert erased.getpixel((20, 65)) == image.getpixel((20, 65))
    assert erased.getpixel((10, 65)) == image.getpixel((10, 65))

    renderer = TextRenderer(options)
    result = renderer.render(erased, regions,
        ['Bản dịch tiếng Việt thứ nhất dài hơn chữ gốc',
         'Câu dịch thứ hai cũng cần nằm trọn trong bóng thoại'])
    assert len(renderer.last_layout) == 2
    for plan in renderer.last_layout:
        x0, y0, x1, y1 = plan['paint_box']
        assert 21 <= x0 < x1 <= 239
        assert 13 <= y0 < y1 <= 127
        assert plan['text'] in ('Bản dịch tiếng Việt thứ nhất dài hơn chữ gốc',
                                'Câu dịch thứ hai cũng cần nằm trọn trong bóng thoại')
    assert result.size == (600, 400)


def test_dialogue_frame_can_grow_to_one_and_a_half_panel_size():
    image = Image.new('RGB', (600, 400), '#26303b')
    ImageDraw.Draw(image).rounded_rectangle(
        (180, 110, 400, 230), radius=14, fill='white', outline='#111111', width=2)
    region = _region('原文', (218, 143, 278, 173))
    ImageDraw.Draw(image).text((227, 148), '原文',
                               font=ImageFont.truetype(str(default_font()), 13), fill='black')
    options = Options(erase_mode='white', foreground='black', font_min=8, font_max=8,
                      stroke=0, mask_expand=1)
    erased = erase_text(image, [region], options)
    text = 'Đây là nội dung dài cần được giữ nguyên đầy đủ. ' * 14

    renderer = TextRenderer(options)
    result = renderer.render(erased, [region], [text])

    plan = renderer.last_layout[0]
    assert plan['layout_strategy'] == 'speech-panel-expanded-wrap'
    x0, y0, x1, y1 = plan['box']
    assert x0 >= 0 and y0 >= 0 and x1 <= image.width and y1 <= image.height
    assert x1-x0 <= 1.5*220+2
    assert y1-y0 <= 1.5*120+2
    assert ''.join(plan['wrapped'].split()) == ''.join(text.split())
    assert result.size == image.size


def test_thought_bubble_short_fragment_joins_panel_and_gets_its_own_lane():
    image = Image.new('RGB', (900, 600), '#52606e')
    draw = ImageDraw.Draw(image)
    draw.ellipse((240, 130, 540, 330), fill='white', outline='#111111', width=3)
    for box in ((270, 294, 318, 340), (315, 310, 362, 350), (360, 318, 405, 355)):
        draw.ellipse(box, fill='white', outline='#111111', width=3)
    font = ImageFont.truetype(str(default_font()), 16)
    draw.text((323, 190), '原文内容较长', font=font, fill='black')
    draw.text((451, 306), '的', font=font, fill='black')
    regions = [_region('原文内容较长', (320, 187, 431, 214)),
               _region('的', (449, 303, 474, 329))]

    detected = _flat_light_bubble_bounds(np.asarray(image), regions)
    associated = _associate_flat_light_bubbles(regions, detected)
    assert detected[0] is not None and detected[1] is None
    assert associated[1] == associated[0]

    options = Options(erase_mode='white', foreground='black', font_min=8, font_max=10,
                      stroke=1, mask_expand=1)
    erased = erase_text(image, regions, options)
    renderer = TextRenderer(options)
    long_text = 'Đoạn suy nghĩ cần được giữ nguyên trọn vẹn.'
    renderer.render(erased, regions, [long_text, 'đúng vậy'])

    first, second = renderer.last_layout
    assert first['layout_strategy'] in ('speech-panel-bounded-wrap', 'speech-panel-expanded-wrap')
    assert not renderer._intersects(first['paint_box'], second['paint_box'])
    assert ''.join(first['wrapped'].split()) == ''.join(long_text.split())


def test_flat_bubble_cleanup_removes_extra_edge_pixels_without_touching_outline():
    image = Image.new('RGB', (360, 240), '#52606e')
    draw = ImageDraw.Draw(image)
    draw.ellipse((60, 30, 300, 205), fill='white', outline='#111111', width=3)
    font = ImageFont.truetype(str(default_font()), 20)
    draw.text((140, 90), '原文', font=font, fill='black')
    # Simulate an anti-aliased source mark just outside the tight OCR polygon.
    draw.point((135, 100), fill='black')
    region = _region('原文', (138, 90, 180, 116))
    options = Options(erase_mode='white', foreground='black', font_min=8, font_max=20,
                      stroke=1, mask_expand=1)

    erased = erase_text(image, [region], options)

    assert erased.getpixel((135, 100)) == (255, 255, 255)
    assert erased.getpixel((60, 120)) == image.getpixel((60, 120))
    assert erased.getpixel((40, 120)) == image.getpixel((40, 120))
