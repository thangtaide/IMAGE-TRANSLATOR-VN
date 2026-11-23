"""Neutral raster/layout regressions for tiny labels beside large dialogue."""
import copy

import numpy as np
import pytest
from PIL import Image,ImageDraw,ImageFont

from core.imaging import TextRenderer,TextLayoutError,build_mask,erase_text,default_font
from core.types import Options
from tests.test_readability import region


@pytest.mark.parametrize('background',[(100,130,170),(130,150,180)])
def test_white_text_without_black_outline_is_removed_on_midtone_scenery(background):
    image=Image.new('RGB',(600,120),background)
    font=ImageFont.truetype(str(default_font()),32)
    draw=ImageDraw.Draw(image);text='Bright letters without black outlines'
    draw.text((20,30),text,font=font,fill='white')
    truth=Image.new('L',image.size);ImageDraw.Draw(truth).text((20,30),text,font=font,fill=255)
    regions=[region(draw.textbbox((20,30),text,font=font))]
    before=np.array(image);mask=build_mask(before,regions)
    assert np.mean(mask[np.array(truth)>128]>0)>.99
    result=np.array(erase_text(image,regions,Options()))
    assert np.count_nonzero(result[np.array(truth)>128].min(1)>220)==0
    np.testing.assert_array_equal(before[mask==0],result[mask==0])


def test_tiny_adjacent_label_rows_share_a_frame_without_blocking_each_other():
    renderer=TextRenderer(Options(font_min=10,font_max=40))
    regions=[region((29,5,74,16),'Label'),region((29,17,78,28),'example.test')]
    original=copy.deepcopy(regions);image=Image.new('RGB',(500,250),'black');before=image.tobytes()
    targets=['Tên nhãn','example.test'];renderer.render(image,regions,targets)
    plan=renderer.last_layout[0]
    assert len(renderer.last_layout)==1 and plan['region_indices']==[0,1]
    assert plan['wrapped'].split()==(' '.join(targets)).split()
    assert regions==original and image.tobytes()==before
    assert plan['font_size']>=10


def test_dense_small_label_is_separated_from_a_long_dialogue_touching_one_pixel():
    renderer=TextRenderer(Options(font_min=10,font_max=40))
    regions=[region((27,2,88,19),'Small label'),region((29,17,82,28),'id.test'),
        region((65,27,679,62),'A long dialogue row')]
    targets=['Nhãn mẫu','id.test','Một câu thoại dài cần giữ đủ nội dung sau khi bố trí lại.']
    renderer.render(Image.new('RGB',(900,500),'#506080'),regions,targets)
    plans=renderer.last_layout
    assert [p['region_indices'] for p in plans]==[[0,1],[2]]
    assert not renderer._intersects(plans[0]['box'],plans[1]['box'])
    assert plans[1]['box'][1]>=29
    assert ' '.join(p['text'] for p in plans).split()==(' '.join(targets)).split()


def test_normal_adjacent_dialogue_rows_are_not_joined_as_tiny_labels():
    renderer=TextRenderer(Options(font_min=10,font_max=16))
    regions=[region((100,30,279,53),'One'),region((100,54,279,77),'Two')]
    renderer.render(Image.new('RGB',(500,300),'white'),regions,['Dòng thứ nhất','Dòng thứ hai'])
    assert len(renderer.last_layout)==2


def test_sparse_band_recovery_still_rejects_an_unbroken_target_wider_than_the_image():
    renderer=TextRenderer(Options(font_min=10,font_max=40));image=Image.new('RGB',(900,500),'white')
    regions=[region((27,2,88,19),'Small label'),region((29,17,82,28),'id.test'),region((65,27,679,62),'Dialogue')]
    before=image.tobytes()
    with pytest.raises(TextLayoutError):renderer.render(image,regions,['Nhãn','X'*1000,'Giữ nguyên nội dung'])
    assert not renderer.last_layout and image.tobytes()==before
