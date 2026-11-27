import numpy as np
from PIL import Image, ImageDraw, ImageFont

from core.imaging import TextRenderer, default_font, erase_text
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
