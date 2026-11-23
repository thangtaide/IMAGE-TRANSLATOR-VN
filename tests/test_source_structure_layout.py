"""Raster layouts preserve OCR structure; no OCR/provider/network calls."""
import copy

import numpy as np
import pytest
from PIL import Image

from core.imaging import TextRenderer,TextLayoutError
from core.types import Options
from tests.test_readability import region


def render(source,text,*,size=20,width=1000,height=400,protected=()):
    renderer=TextRenderer(Options(font_min=size,font_max=size))
    image=Image.new('RGB',(width,height),'#282828')
    before=image.tobytes();original=copy.deepcopy(source)
    result=renderer.render(image,[source],[text],protected_regions=protected)
    p=renderer.last_layout[0]
    assert source==original and image.tobytes()==before
    assert p['wrapped'].split()==text.split()
    assert p['font_size']==size
    x,y,z,t=p['box'];a,b,c,d=p['paint_box']
    assert 0<=x<=a<c<=z<=width and 0<=y<=b<d<=t<=height
    changed=np.any(np.array(result)!=np.array(image),axis=2)
    allowed=np.zeros(changed.shape,dtype=bool);allowed[y:t,x:z]=True
    assert not np.any(changed & ~allowed)
    for other in protected:assert not renderer._intersects(p['box'],other.box)
    return p


@pytest.mark.parametrize('size',[10,24,40])
def test_one_line_widens_at_requested_font_instead_of_becoming_two_lines(size):
    source=region((350,160,470,160+size),'通知')
    p=render(source,'Thông báo mới dành cho bạn',size=size,width=1400)
    assert p['source_line_count']==1 and p['structure_preserved']
    assert len(p['wrapped'].splitlines())==1
    assert p['box'][2]-p['box'][0]>120


@pytest.mark.parametrize('lines',[2,3,4])
def test_multiline_source_keeps_corresponding_rows_without_flattening(lines):
    source=region((350,100,490,100+lines*16),'\n'.join(['源文字']*lines))
    text='Các dòng chữ tiếng Việt vẫn giữ cấu trúc và nội dung đầy đủ để dễ đọc'
    p=render(source,text,size=16)
    assert p['source_line_count']==lines
    assert len(p['wrapped'].splitlines())==lines and p['structure_preserved']


def test_provider_line_break_does_not_force_two_rows_for_a_single_row_source():
    p=render(region((350,160,480,185),'横排文字'),'Thông báo\nmới cho bạn')
    assert len(p['wrapped'].splitlines())==1


def test_old_flattened_ocr_block_uses_geometry_to_keep_a_paragraph():
    source=region((350,100,430,220),'这是多行的中文内容需要保持原来的结构')
    p=render(source,'Một đoạn văn nhiều dòng cần giữ cấu trúc ban đầu.',size=14)
    assert p['source_line_count']>1
    assert len(p['wrapped'].splitlines())>1


def test_horizontal_room_above_and_below_is_not_mistaken_for_a_blocker():
    p=render(region((350,140,470,165),'通知'),'Thông báo mới dành cho bạn',
        protected=[region((100,90,900,110),'123'),region((100,195,900,220),'456')])
    assert len(p['wrapped'].splitlines())==1


def test_horizontal_blockers_allow_wrapping_as_a_secondary_fallback():
    p=render(region((140,140,320,165),'通知'),'Thông báo mới dành cho bạn',width=460,
        protected=[region((0,0,139,400),'123'),region((321,0,460,400),'456')])
    assert len(p['wrapped'].splitlines())>1
    assert not p['structure_preserved']


def test_structure_never_allows_overflow_or_truncation_when_no_space_exists():
    renderer=TextRenderer(Options(font_min=24,font_max=24))
    image=Image.new('RGB',(80,30),'white');before=image.tobytes()
    with pytest.raises(TextLayoutError):renderer.render(image,[region((0,0,80,30),'通知')],['Không được cắt bỏ nội dung này'])
    assert not renderer.last_layout and image.tobytes()==before
