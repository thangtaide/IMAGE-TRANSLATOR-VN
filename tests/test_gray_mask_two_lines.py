"""Real raster regressions for faded outlines and font-based two-line frames."""
import numpy as np
import pytest
from PIL import Image,ImageDraw,ImageFont

from core.imaging import TextRenderer,TextLayoutError,TextRemovalError,build_mask,erase_text
from core.types import Options
from tests.test_readability import region


@pytest.mark.parametrize('level',[85,110,145])
def test_small_faded_outlined_letters_are_removed_without_touching_border(level):
    image=Image.new('RGB',(260,90),'black')
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',14)
    draw=ImageDraw.Draw(image)
    draw.line((0,10,259,10),fill=(level,)*3,width=2)
    text='mail@example.test';xy=(35,35)
    draw.text(xy,text,font=font,fill=(level,)*3,stroke_width=1,stroke_fill=(25,)*3)
    truth=Image.new('L',image.size)
    ImageDraw.Draw(truth).text(xy,text,font=font,fill=255)
    regions=[region(draw.textbbox(xy,text,font=font))]
    before=np.array(image);mask=build_mask(before,regions)
    assert np.mean(mask[np.array(truth)>100]>0)>.97
    assert not mask[9:12].any()
    result=np.array(erase_text(image,regions,Options()))
    assert result[np.array(truth)>100].mean()<before[np.array(truth)>100].mean()*.4
    np.testing.assert_array_equal(before[mask==0],result[mask==0])
    np.testing.assert_array_equal(before[9:12],result[9:12])


def test_blank_region_still_fails_and_does_not_invent_a_removal_mask():
    image=Image.new('RGB',(260,90),(95,95,95))
    regions=[region((35,35,200,50))]
    assert not build_mask(np.array(image),regions).any()
    with pytest.raises(TextRemovalError):erase_text(image,regions,Options())


@pytest.mark.parametrize('size',[10,24,40])
def test_two_lines_get_full_font_metrics_and_ten_pixels_of_room(size):
    renderer=TextRenderer(Options(font_min=size,font_max=size))
    font=ImageFont.truetype(str(renderer.font_path),size)
    text='Tiếng Việt có dấu\nĐủ hai dòng chữ'
    draw=ImageDraw.Draw(Image.new('RGB',(1,1)))
    width=int(max(draw.textlength(line,font=font) for line in text.splitlines()))+20
    image=Image.new('RGB',(width+100,400),'#151515')
    source=region((50,180,50+width,180+size),'First\nSecond')
    original=image.tobytes();result=renderer.render(image,[source],[text])
    plan=renderer.last_layout[0]
    ascent,descent=font.getmetrics()
    assert plan['font_size']==size and plan['layout_strategy']=='source-structure-horizontal'
    assert len(plan['wrapped'].splitlines())==2
    assert plan['wrapped'].split()==text.split()
    assert plan['box'][3]-plan['box'][1]>=2*(ascent+descent+2*renderer.options.stroke)+plan['spacing']+10
    assert plan['paint_box'][1]>=plan['box'][1]+5
    assert plan['paint_box'][3]<=plan['box'][3]-5
    assert image.tobytes()==original and result.size==image.size


def test_two_line_source_keeps_the_configured_large_type():
    renderer=TextRenderer(Options(font_min=24,font_max=24))
    image=Image.new('RGB',(500,300),'black')
    renderer.render(image,[region((40,120,420,140),'First\nSecond')],['Dòng thứ nhất\nDòng thứ hai'])
    assert renderer.last_layout[0]['font_size']==24
    assert renderer.last_layout[0]['layout_strategy']=='source-structure-horizontal'


def test_two_line_growth_does_not_cover_a_protected_region():
    renderer=TextRenderer(Options(font_min=24,font_max=24))
    image=Image.new('RGB',(250,100),'white')
    before=image.tobytes()
    with pytest.raises(TextLayoutError):
        renderer.render(image,[region((10,40,240,55))],['Dòng một\nDòng hai'],
            protected_regions=[region((0,0,250,39),'123'),region((0,56,250,100),'456')])
    assert not renderer.last_layout and image.tobytes()==before
