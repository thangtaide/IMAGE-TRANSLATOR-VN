from __future__ import annotations

import os
import math
import re
import tempfile
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

from core.paths import ASSETS
from core.types import LayoutError, OCRResult, Options

SUPPORTED = {'.png', '.jpg', '.jpeg', '.webp', '.bmp'}
IMAGING_REVISION = 'readable-outline-layout-v19-panel-boundary-separation'
# Cỡ chữ dễ đọc trong bóng thoại: nếu bản dịch chỉ vừa làn của bóng khi thu nhỏ dưới mức này, thử khung
# nới 1,5× ở cỡ >= mức này trước (người dùng chốt 29/11/2026). Không vừa thì vẫn dùng cỡ nhỏ trong làn.
READABLE_FONT_SIZE = 12
EMPTY_MASK_FALSE_POSITIVE_TEXTS = frozenset({'福', '3子'})
# Nhóm chữ nhỏ hoặc ngắn (thường là OCR nhận nhầm, watermark, ký hiệu) không xếp được bản dịch thì
# giữ nguyên pixel gốc của nhóm và vẫn xuất trang. Thoại dài không vừa vẫn làm cả trang về ảnh gốc.
# Một vùng được nới nếu thỏa một trong hai điều kiện dưới đây.
TOLERATED_REGION_MAX_CHARS = 4
TOLERATED_REGION_MAX_AREA_RATIO = .002
# Đệm thêm quanh lề mask khi khôi phục pixel gốc: phủ phần giãn mask và đệm dọn bóng thoại (tối đa 5px).
RESTORE_EXTRA_PADDING = 6


class TextRemovalError(ValueError):
    code = 'TEXT_REMOVAL_FAILED'

    def __init__(self, message, diagnostic_code='UNCLASSIFIED'):
        super().__init__(message)
        self.diagnostic_code = diagnostic_code


class TextLayoutError(LayoutError):
    code = 'LAYOUT_UNFIT'

    def __init__(self, message, diagnostic_code='UNCLASSIFIED'):
        super().__init__(message)
        self.diagnostic_code = diagnostic_code


def default_font() -> Path:
    bundled = ASSETS / 'fonts/NotoSans-Regular.ttf'
    if bundled.is_file():
        return bundled
    # Runtime use of a Windows-installed font; never redistributed with the app.
    for path in [Path('C:/Windows/Fonts/arial.ttf'), Path('C:/Windows/Fonts/segoeui.ttf')]:
        if path.is_file():
            return path
    raise FileNotFoundError('Thiếu font. Cài Noto Sans bằng scripts/download_assets.py hoặc chọn TTF trong Cài đặt.')


def open_image(path: Path) -> Image.Image:
    with Image.open(path) as image:
        if image.width * image.height > 65_000_000:
            raise MemoryError('Ảnh vượt 65 triệu pixel; chia ảnh trước khi xử lý để giới hạn RAM.')
        if getattr(image, 'n_frames', 1) > 1:
            raise ValueError('Ảnh động không được hỗ trợ; xuất từng khung thành ảnh tĩnh.')
        # Keep encoded dimensions: do not apply EXIF rotation silently.
        image.load()
        return image.convert('RGBA' if 'A' in image.getbands() or 'transparency' in image.info else 'RGB')


def _outlined_glyph_mask(rgb, polygon, scale, image_edges, *, light_threshold=200, faint=False):
    """Local light seeds plus dark outline/shadow; never fill a whole OCR box."""
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    light = ((gray >= light_threshold) & (rgb.max(2).astype(int)-rgb.min(2) <= 55)).astype(np.uint8)*255
    dark = (gray <= min(90, light_threshold-25)).astype(np.uint8)*255
    radius = max(3, min(8, round(scale*.25)))
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*radius+1,2*radius+1))
    support_radius = max(3, min(8, round(scale*.18)))
    support = cv2.dilate(polygon, cv2.getStructuringElement(cv2.MORPH_ELLIPSE,
        (2*support_radius+1,2*support_radius+1)))
    # Light pixels just outside the support: a light seed touching them is the
    # interior of a speech bubble continuing past the text, not an outlined
    # glyph body. Its dark halo would be the bubble outline, so skip it.
    outside_light = light.copy()
    outside_light[support > 0] = 0
    outside_light = cv2.dilate(outside_light, np.ones((3,3),np.uint8))
    light[support == 0] = 0
    near_dark = cv2.dilate(dark, kernel)
    count, labels, stats, _ = cv2.connectedComponentsWithStats(light, connectivity=8)
    selected = np.zeros(gray.shape, np.uint8)
    support_pixels = np.count_nonzero(support)
    for label in range(1,count):
        x,y,width,height,area = stats[label]
        crosses = ((x == 0 and not image_edges[0]) or (y == 0 and not image_edges[1]) or
            (x+width == gray.shape[1] and not image_edges[2]) or
            (y+height == gray.shape[0] and not image_edges[3]))
        if crosses or area < 3 or height > scale*(2 if faint else 1.5) or area > support_pixels*(.9 if faint else .65):
            continue
        component = labels == label
        if np.count_nonzero(polygon[component]) < area*.35 or np.count_nonzero(near_dark[component]) < area*.55:
            continue
        if np.any(outside_light[component]):
            continue
        contours,_ = cv2.findContours(component.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        filled = np.zeros(gray.shape,np.uint8)
        cv2.drawContours(filled,contours,-1,255,cv2.FILLED)
        halo = cv2.dilate(filled,kernel)
        filled[(halo > 0) & (gray <= 110)] = 255
        selected |= cv2.dilate(filled,np.ones((3,3),np.uint8))
    return selected


def _faint_outline_mask(rgb, region):
    """Recover gray outlined glyphs missed by the white-body detector.

    A wider inspection ROI keeps neighbouring letters from being mistaken for
    artwork crossing the crop. Seeds still need polygon support, dark contrast,
    component size limits and must not cross an internal ROI edge.
    """
    x0,y0,x1,y1 = region.box
    scale = max(1,min(x1-x0,y1-y0))
    margin = max(16,min(40,scale))
    x0,y0 = max(0,x0-margin),max(0,y0-margin)
    x1,y1 = min(rgb.shape[1],x1+margin+1),min(rgb.shape[0],y1+margin+1)
    patch = rgb[y0:y1,x0:x1]
    if patch.size == 0:
        return None
    polygon = np.zeros(patch.shape[:2],np.uint8)
    cv2.fillPoly(polygon,[np.round(region.polygon).astype(np.int32)-[x0,y0]],255)
    gray = cv2.cvtColor(patch,cv2.COLOR_RGB2GRAY)
    values = gray[polygon>0]
    if not values.size or np.percentile(values,90)-np.percentile(values,10)<25:
        return None
    # Faded watermark outlines have mid-gray bodies, not merely a few bright
    # pixels at their tips. Split the actual local tones instead of using a
    # high percentile, which leaves most letters behind after inpainting.
    threshold,_ = cv2.threshold(values.reshape(-1,1),0,255,cv2.THRESH_BINARY+cv2.THRESH_OTSU)
    threshold = int(np.clip(threshold+1,45,180))
    if np.percentile(values,90)>=200:
        return None  # The normal light/dark text path already handles this.
    selected = _outlined_glyph_mask(patch,polygon,scale,
        (x0==0,y0==0,x1==rgb.shape[1],y1==rgb.shape[0]),light_threshold=threshold,faint=True)
    return (x0,y0,x1,y1),selected


def _bright_contrast_glyph_mask(rgb,polygon,scale,image_edges):
    """White strokes on midtone scenery need contrast, not a black outline."""
    gray=cv2.cvtColor(rgb,cv2.COLOR_RGB2GRAY)
    radius=max(2,min(8,round(scale*.18)))
    background=cv2.morphologyEx(gray,cv2.MORPH_OPEN,
        cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*radius+1,2*radius+1)))
    contrast=gray.astype(np.int16)-background.astype(np.int16)
    seeds=((gray>=200)&(contrast>=28)&(rgb.max(2).astype(int)-rgb.min(2)<=70)).astype(np.uint8)*255
    count,labels,stats,_=cv2.connectedComponentsWithStats(seeds,connectivity=8)
    selected=np.zeros(gray.shape,np.uint8)
    for label in range(1,count):
        x,y,w,h,area=stats[label];component=labels==label
        crosses=((x==0 and not image_edges[0]) or (y==0 and not image_edges[1]) or
            (x+w==gray.shape[1] and not image_edges[2]) or (y+h==gray.shape[0] and not image_edges[3]))
        if (crosses or area<3 or h>scale*1.5 or area>np.count_nonzero(polygon)*.65 or
            (w>scale*8 and h<scale*.2) or np.count_nonzero(polygon[component])<area*.35):continue
        selected[component]=255
    return cv2.dilate(selected,np.ones((3,3),np.uint8))


def build_mask(rgb: np.ndarray, regions: list[OCRResult], expansion: int = 1) -> np.ndarray:
    """Include glyph tails outside tight OCR boxes, protecting connected borders.

    Connected components crossing an internal ROI edge are treated as artwork.
    This is conservative on textured backgrounds; preview/custom masks remain
    necessary where character strokes and artwork are physically connected.
    """
    mask = np.zeros(rgb.shape[:2], dtype=np.uint8)
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    for region in regions:
        x0, y0, x1, y1 = region.box
        # OCR often trims antialiasing, radicals and punctuation at the edges.
        scale = max(1,min(x1-x0,y1-y0))
        margin = max(5,min(24,round(scale*.35)))
        x0, y0 = max(0, x0-margin), max(0, y0-margin)
        x1, y1 = min(rgb.shape[1], x1+margin+1), min(rgb.shape[0], y1+margin+1)
        patch = gray[y0:y1, x0:x1]
        if patch.size == 0:
            continue
        polygon_mask = np.zeros(patch.shape, dtype=np.uint8)
        polygon = np.round(region.polygon).astype(np.int32) - np.array([x0, y0], dtype=np.int32)
        cv2.fillPoly(polygon_mask, [polygon], 255)
        threshold, dark = cv2.threshold(patch, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        rim = np.concatenate([patch[0], patch[-1], patch[:, 0], patch[:, -1]])
        glyph = dark if np.median(rim) > threshold else cv2.bitwise_not(dark)
        near = cv2.dilate(polygon_mask, np.ones((margin*2+1, margin*2+1), np.uint8))
        _, labels, stats, _ = cv2.connectedComponentsWithStats(glyph, connectivity=8)
        selected = np.zeros(patch.shape, dtype=np.uint8)
        protected = np.zeros(patch.shape, dtype=np.uint8)
        for label in range(1, len(stats)):
            left, top, width, height, area = stats[label]
            component = labels == label
            crosses = ((left == 0 and x0 > 0) or (top == 0 and y0 > 0) or
                       (left+width == patch.shape[1] and x1 < rgb.shape[1]) or
                       (top+height == patch.shape[0] and y1 < rgb.shape[0]))
            if crosses:
                protected[component] = 255
            elif np.any(near[component]):
                # Keep whole components so a tight polygon cannot clip a stroke.
                selected[component] = 255
        if expansion:
            k = max(0, min(8, expansion)) * 2 + 1
            selected = cv2.dilate(selected, np.ones((k, k), np.uint8))
        # Also guard the antialiased edge of a detected border against dilation.
        protected = cv2.dilate(protected, np.ones((3, 3), np.uint8))
        selected[protected > 0] = 0
        selected |= _outlined_glyph_mask(rgb[y0:y1,x0:x1],polygon_mask,scale,
            (x0 == 0,y0 == 0,x1 == rgb.shape[1],y1 == rgb.shape[0]))
        selected |= _bright_contrast_glyph_mask(rgb[y0:y1,x0:x1],polygon_mask,scale,
            (x0==0,y0==0,x1==rgb.shape[1],y1==rgb.shape[0]))
        mask[y0:y1, x0:x1] |= selected
        fallback = _faint_outline_mask(rgb,region)
        if fallback is not None:
            (a,b,c,d),faint = fallback
            mask[b:d,a:c] |= faint
    return mask


def skip_empty_mask_false_positives(image: Image.Image, regions: list[OCRResult],
                                    options: Options) -> tuple[list[OCRResult], int]:
    """Remove OCR regions with no erase pixels before translation or rendering.

    The region's own erase mask is the evidence: if it is empty, there is no
    visible glyph to remove, so translating it would risk overlaying artwork.
    """
    if not regions:
        return regions, 0

    custom_mask = None
    rgb = None
    if options.erase_mode == 'custom':
        if not options.mask_path:
            return regions, 0  # Let erase_text report the existing configuration error.
        try:
            with Image.open(options.mask_path) as mask_image:
                if mask_image.size != image.size:
                    return regions, 0  # Preserve the existing size validation error.
                custom_mask = np.array(mask_image.convert('L'))
        except (OSError, ValueError):
            return regions, 0  # Preserve the existing unreadable-mask error.
    else:
        rgb = np.array(image.convert('RGB'))

    kept = []
    skipped = 0
    for region in regions:
        region_mask = custom_mask if custom_mask is not None else build_mask(rgb, [region], options.mask_expand)
        x0, y0, x1, y1 = region.box
        roi = region_mask[max(0, y0):min(region_mask.shape[0], y1 + 1),
                          max(0, x0):min(region_mask.shape[1], x1 + 1)]
        if roi.size and np.any(roi):
            kept.append(region)
        else:
            skipped += 1
    return kept, skipped


def _flat_light_bubble_bounds(rgb: np.ndarray, regions: list[OCRResult]):
    """Find a flat, light speech-panel component that contains each OCR box.

    This deliberately recognizes only large neutral-light connected areas. It
    is used as a conservative local cleanup/layout boundary, never as OCR.
    Returned boxes use the half-open convention used by PIL crop/layout code.
    """
    if not regions:
        return []
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    neutral = np.ptp(rgb, axis=2) <= 30
    light = ((gray >= 225) & neutral).astype(np.uint8)
    _, labels, stats, _ = cv2.connectedComponentsWithStats(light, connectivity=8)
    image_area = gray.shape[0] * gray.shape[1]
    found = []
    for region in regions:
        x0, y0, x1, y1 = region.box
        x0, y0 = max(0, x0), max(0, y0)
        x1, y1 = min(gray.shape[1], x1), min(gray.shape[0], y1)
        area = max(0, x1-x0) * max(0, y1-y0)
        candidates = []
        if area:
            roi = labels[y0:y1, x0:x1]
            roi_labels, roi_counts = np.unique(roi[roi > 0], return_counts=True)
            for label, overlap in zip(roi_labels, roi_counts):
                bx, by, bw, bh, component_area = stats[label]
                # Reject page backgrounds and tiny white marks. A real bubble
                # should overlap the OCR box and be substantially larger.
                if (bw <= (x1-x0)*1.02 or bh <= (y1-y0)*1.02 or
                        component_area < area*.3 or
                        component_area > min(image_area*.12, area*20)):
                    continue
                if overlap < area*.08:
                    continue
                candidates.append((overlap, component_area,
                                   (int(bx), int(by), int(bx+bw), int(by+bh))))
        if candidates:
            _, _, bounds = max(candidates, key=lambda item: (item[0], item[1]))
            found.append(bounds)
        else:
            found.append(None)
    return found


def _associate_flat_light_bubbles(regions: list[OCRResult], bounds: list[tuple | None]):
    """Associate tight OCR fragments with a detected panel that contains them.

    Short fragments near thought-bubble scallops can fail the connected
    component size test on their own. Reuse a neighboring detected panel only
    when the fragment center and most of its area are inside the panel.
    """
    panels = sorted({bound for bound in bounds if bound is not None},
                    key=lambda panel: (panel[2]-panel[0])*(panel[3]-panel[1]))
    associated = []
    for region, direct in zip(regions, bounds):
        if direct is not None:
            associated.append(direct)
            continue
        x0, y0, x1, y1 = region.box
        area = max(0, x1-x0)*max(0, y1-y0)
        if not area:
            associated.append(None)
            continue
        center_x, center_y = (x0+x1)/2, (y0+y1)/2
        candidates = []
        for panel in panels:
            px0, py0, px1, py1 = panel
            overlap = max(0, min(x1, px1)-max(x0, px0))*max(0, min(y1, py1)-max(y0, py0))
            if px0 <= center_x < px1 and py0 <= center_y < py1 and overlap/area >= .5:
                candidates.append((overlap/area, -(px1-px0)*(py1-py0), panel))
        associated.append(max(candidates)[2] if candidates else None)
    return associated


def is_tolerated_region(region: OCRResult, image_size) -> bool:
    """Small or short OCR region whose own layout failure may keep its source pixels."""
    if sum(1 for char in region.text if not char.isspace()) <= TOLERATED_REGION_MAX_CHARS:
        return True
    x0, y0, x1, y1 = region.box
    width = max(0, min(image_size[0], x1)-max(0, x0))
    height = max(0, min(image_size[1], y1)-max(0, y0))
    return width*height <= TOLERATED_REGION_MAX_AREA_RATIO*image_size[0]*image_size[1]


def _bubble_interior_masks(rgb: np.ndarray, panels) -> dict:
    """Hole-filled interior of each detected light panel, eroded off its outline.

    Panel bounds are rectangles while the bubble itself is usually an ellipse
    or a cloud; cleanup must stay inside the actual light area plus the holes
    left by the glyphs, never the rectangle corners over outline or artwork.
    """
    panels = {panel for panel in panels if panel is not None}
    if not panels:
        return {}
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    light = ((gray >= 225) & (np.ptp(rgb, axis=2) <= 30)).astype(np.uint8)
    _, labels, stats, _ = cv2.connectedComponentsWithStats(light, connectivity=8)
    interiors = {}
    for panel in panels:
        x0, y0, x1, y1 = panel
        crop = np.zeros((y1-y0, x1-x0), np.uint8)
        for label in range(1, len(stats)):
            bx, by, bw, bh, _ = stats[label]
            if (bx, by, bx+bw, by+bh) == panel:
                crop[labels[y0:y1, x0:x1] == label] = 255
        contours, _ = cv2.findContours(crop, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        filled = np.zeros_like(crop)
        cv2.drawContours(filled, contours, -1, 255, cv2.FILLED)
        interiors[panel] = cv2.erode(filled, np.ones((3, 3), np.uint8)) > 0
    return interiors


def restore_regions(erased: Image.Image, source: Image.Image, regions: list[OCRResult],
                    restore_indices, keep_indices, mask_expand: int) -> Image.Image:
    """Put source pixels back around regions that will not receive a translation.

    The window covers the erase mask margin around each OCR box. Pixels inside
    the same window of a region that is still translated are left erased so
    restoring one label cannot bring back a neighbour's source glyphs.
    """
    if not restore_indices:
        return erased
    width, height = erased.size

    def window(region):
        x0, y0, x1, y1 = region.box
        margin = max(5, min(24, round(max(1, min(x1-x0, y1-y0))*.35)))+int(mask_expand)+RESTORE_EXTRA_PADDING
        return max(0, x0-margin), max(0, y0-margin), min(width, x1+margin), min(height, y1+margin)

    restore = np.zeros((height, width), bool)
    for index in restore_indices:
        x0, y0, x1, y1 = window(regions[index])
        restore[y0:y1, x0:x1] = True
    for index in keep_indices:
        x0, y0, x1, y1 = window(regions[index])
        restore[y0:y1, x0:x1] = False
    output = np.array(erased)
    output[restore] = np.array(source.convert(erased.mode))[restore]
    return Image.fromarray(output)


def erase_text(image: Image.Image, regions: list[OCRResult], options: Options) -> Image.Image:
    rgb = np.array(image.convert('RGB'))
    if not regions:
        return image.copy()
    mask = build_mask(rgb, regions, options.mask_expand)
    if options.erase_mode == 'custom':
        if not options.mask_path:
            raise ValueError('Chọn ảnh mask tùy chỉnh trong Cài đặt')
        with Image.open(options.mask_path) as custom:
            if custom.size != image.size:
                raise ValueError('Kích thước mask phải trùng ảnh nguồn')
            mask = np.array(custom.convert('L'))
    for region in regions:
        x0,y0,x1,y1 = region.box
        if not np.any(mask[max(0,y0):min(mask.shape[0],y1+1), max(0,x0):min(mask.shape[1],x1+1)]):
            raise TextRemovalError('TEXT_REMOVAL_FAILED: mask rỗng trong vùng OCR; không render chồng chữ gốc.',
                                   'EMPTY_REGION_MASK')
    if options.erase_mode == 'white':
        rgb[mask > 0] = 255
    else:
        try:
            rgb = cv2.inpaint(rgb, mask, 3, cv2.INPAINT_TELEA)
        except cv2.error as exc:
            raise TextRemovalError('TEXT_REMOVAL_FAILED: inpainting thất bại; không render bản dịch.',
                                   'INPAINT_FAILED') from exc
    # OCR polygons are often tight around the glyph bodies and miss faint
    # antialiasing. On a detected flat speech panel, clean the complete OCR
    # rectangle but never cross the panel's connected light boundary.
    source_rgb = np.array(image.convert('RGB'))
    bubble_bounds = _associate_flat_light_bubbles(
        regions, _flat_light_bubble_bounds(source_rgb, regions))
    interiors = _bubble_interior_masks(source_rgb, bubble_bounds)
    for region, bounds in zip(regions, bubble_bounds):
        if bounds is None:
            continue
        bx0, by0, bx1, by1 = bounds
        # Clear extra pixels around tight OCR crops so anti-aliased marks do
        # not remain beside thought-bubble text, but only inside the bubble's
        # real interior (see _bubble_interior_masks), not its rectangle corners.
        x0, y0, x1, y1 = region.box
        padding = max(2, min(5, int(options.mask_expand)+2))
        x0, y0, x1, y1 = x0-padding, y0-padding, x1+padding, y1+padding
        x0, y0, x1, y1 = max(x0,bx0), max(y0,by0), min(x1,bx1), min(y1,by1)
        if x1 <= x0 or y1 <= y0:
            continue
        fill = np.full(3, 255, dtype=np.uint8)
        if options.erase_mode != 'white':
            component = source_rgb[by0:by1,bx0:bx1]
            gray_component = cv2.cvtColor(component, cv2.COLOR_RGB2GRAY)
            neutral_component = np.ptp(component,axis=2) <= 30
            pixels = component[(gray_component >= 225) & neutral_component]
            if pixels.size:
                fill = np.median(pixels,axis=0).astype(np.uint8)
        inside = interiors[bounds][y0-by0:y1-by0, x0-bx0:x1-bx0]
        rgb[y0:y1,x0:x1][inside] = fill
    if rgb is None or rgb.shape != (image.height,image.width,3) or rgb.dtype != np.uint8:
        raise TextRemovalError('TEXT_REMOVAL_FAILED: ảnh sau inpaint không hợp lệ.', 'INVALID_INPAINT_OUTPUT')
    result = Image.fromarray(rgb)
    if image.mode == 'RGBA':
        result.putalpha(image.getchannel('A'))
    return result


class TextRenderer:
    def __init__(self, options: Options):
        self.options = options
        self.font_path = Path(options.font) if options.font else default_font()
        self.last_layout = []
        self.skipped_regions = []
        if not self.font_path.is_file():
            raise FileNotFoundError(f'Không tìm thấy font: {self.font_path}')

    def _wrap(self, text: str, font: ImageFont.FreeTypeFont, width: int, draw: ImageDraw.ImageDraw) -> str | None:
        lines = []
        for paragraph in text.split('\n'):
            line = ''
            for word in paragraph.split():
                candidate = (line + ' ' + word).strip()
                if draw.textlength(candidate, font=font) + 2*self.options.stroke <= width:
                    line = candidate
                else:
                    if line:
                        lines.append(line)
                    if draw.textlength(word, font=font) + 2*self.options.stroke > width:
                        return None
                    line = word
            lines.append(line)
        return '\n'.join(lines)

    @staticmethod
    def _intersects(a, b):
        return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]

    def _fit_text(self, text, width, height, draw, *, minimum_only=False, alternate_wrap=False, minimum=None):
        sizes = (self.options.font_min,) if minimum_only else range(
            self.options.font_max, max(self.options.font_min, minimum or 0)-1, -1)
        for size in sizes:
            font = ImageFont.truetype(str(self.font_path), size)
            spacing = max(0, min(self.options.line_spacing, size // 4))
            widths = (width, max(1,int(width*.9)), max(1,int(width*.8))) if alternate_wrap else (width,)
            for wrap_width in dict.fromkeys(widths):
                wrapped = self._wrap(text, font, wrap_width, draw)
                if wrapped is None:
                    continue
                bbox = draw.multiline_textbbox((0, 0), wrapped, font=font, spacing=spacing,
                                              align=self.options.alignment, stroke_width=self.options.stroke)
                if bbox[2]-bbox[0] <= width and bbox[3]-bbox[1] <= height:
                    return font, wrapped, spacing, bbox
        return None

    def _expand_two_lines(self, image, source_box, text, obstacles, draw, *, above_size=0):
        """Reserve two full font lines plus 10 px before reducing readable type."""
        x0,y0,x1,y1 = source_box
        width = x1-x0
        alpha = image.getchannel('A') if image.mode == 'RGBA' else None
        for size in range(self.options.font_max,max(self.options.font_min,above_size+1)-1,-1):
            font = ImageFont.truetype(str(self.font_path),size)
            spacing = max(0,min(self.options.line_spacing,size//4))
            wrapped = self._wrap(text,font,width-10,draw)
            if wrapped is None or len(wrapped.splitlines()) != 2:
                continue
            ascent,descent = font.getmetrics()
            bbox = draw.multiline_textbbox((0,0),wrapped,font=font,spacing=spacing,
                align=self.options.alignment,stroke_width=self.options.stroke)
            line_height = ascent+descent+2*self.options.stroke
            height = max(y1-y0,2*line_height+spacing+10,math.ceil(bbox[3]-bbox[1])+10)
            if height>image.height or bbox[2]-bbox[0]>width-10:
                continue
            positions = [(y0+y1-height)//2,y0,y1-height]
            for start in dict.fromkeys(max(0,min(image.height-height,y)) for y in positions):
                box = [x0,start,x1,start+height]
                if not (start<=y0 and start+height>=y1):
                    continue
                if any(self._intersects(box,other) for other in obstacles):
                    continue
                if alpha is not None and alpha.crop(box).getextrema()!=(255,255):
                    continue
                return box,(font,wrapped,spacing,bbox)
        return None

    @staticmethod
    def _source_line_count(regions):
        """Estimate source rows from explicit breaks, OCR geometry and text mass.

        Legacy OCR caches flattened grouped lines to spaces. Their row count
        is therefore a geometric estimate, not a recovered exact transcript.
        """
        rows = []
        for region in sorted(regions,key=lambda r:r.box[1]):
            x0,y0,x1,y1 = region.box
            explicit = len(region.text.splitlines())
            units = sum(1 if ord(c)>0x2fff else .55 for c in region.text if not c.isspace())
            count = max(1,explicit,round(math.sqrt(units*max(1,y1-y0)/max(1,x1-x0))))
            for row in rows:
                overlap = min(y1,row[1])-max(y0,row[0])
                if overlap>=.5*min(y1-y0,row[1]-row[0]):
                    row[:] = [min(y0,row[0]),max(y1,row[1]),max(count,row[2])]
                    break
            else:
                rows.append([y0,y1,count])
        return max(1,sum(row[2] for row in rows))

    def _expand_source_structure(self,image,source_box,text,line_count,obstacles,draw):
        """Keep source rows, widening before adding rows or shrinking the type."""
        x0,y0,x1,y1 = source_box
        original_width,original_height = x1-x0,y1-y0
        # Keep type proportionate to the source rows, unless the configured
        # minimum itself needs more height. Do not inflate every label to max.
        ceiling = self.options.font_min
        for size in range(self.options.font_max,self.options.font_min-1,-1):
            ascent,descent = ImageFont.truetype(str(self.font_path),size).getmetrics()
            if (ascent+descent+2*self.options.stroke)*line_count<=original_height:
                ceiling = size
                break
        alpha = image.getchannel('A') if image.mode=='RGBA' else None
        flat_text = ' '.join(text.split())
        content = text if len(text.splitlines())==line_count else flat_text
        for size in range(ceiling,self.options.font_min-1,-1):
            font = ImageFont.truetype(str(self.font_path),size)
            spacing = max(0,min(self.options.line_spacing,size//4))
            # Find the narrowest greedy wrap needing no more source rows.
            lo,hi = 1,image.width-10
            while lo<hi:
                mid = (lo+hi)//2
                wrapped = self._wrap(content,font,mid,draw)
                if wrapped is not None and len(wrapped.splitlines())<=line_count:
                    hi = mid
                else:
                    lo = mid+1
            wrap_width = max(original_width-10,lo) if line_count==1 else lo
            wrapped = self._wrap(content,font,wrap_width,draw)
            if wrapped is None or len(wrapped.splitlines())>line_count:
                continue
            bbox = draw.multiline_textbbox((0,0),wrapped,font=font,spacing=spacing,
                align=self.options.alignment,stroke_width=self.options.stroke)
            width = max(original_width,math.ceil(bbox[2]-bbox[0])+10,wrap_width+10)
            ascent,descent = font.getmetrics()
            actual_lines = len(wrapped.splitlines())
            height = max(original_height,math.ceil(bbox[3]-bbox[1])+10,
                actual_lines*(ascent+descent+2*self.options.stroke)+(actual_lines-1)*spacing+10)
            if width>image.width or height>image.height:
                continue
            xs = [(x0+x1-width)//2,x0,x1-width]
            ys = [(y0+y1-height)//2,y0,y1-height]
            for x in dict.fromkeys(max(0,min(image.width-width,p)) for p in xs):
                for y in dict.fromkeys(max(0,min(image.height-height,p)) for p in ys):
                    box = [x,y,x+width,y+height]
                    if not (x<=x0 and y<=y0 and x+width>=x1 and y+height>=y1):
                        continue
                    if any(self._intersects(box,other) for other in obstacles):
                        continue
                    if alpha is not None and alpha.crop(box).getextrema()!=(255,255):
                        continue
                    return box,(font,wrapped,spacing,bbox)
        return None

    def _expand_on_flat_background(self, image, source_box, text, obstacles, draw):
        """Bounded, pixel-checked fallback; never infer free space from box geometry.

        Only new pixels in the same local, nearly flat connected background as
        the erased source box are eligible. Strong edges, texture, alpha and
        other OCR/protected/planned rectangles stop growth. Accepted old layouts
        never enter this method.
        """
        x0,y0,x1,y1 = source_box
        width,height = x1-x0,y1-y0
        dx = min(96,max(12,math.ceil(width*.4)))
        dy = min(64,max(8,height*2))
        roi = [max(0,x0-dx),max(0,y0-dy),min(image.width,x1+dx),min(image.height,y1+dy)]
        if (roi[2]-roi[0])*(roi[3]-roi[1]) > 2_000_000:
            return None
        patch = np.array(image.crop(tuple(roi)).convert('RGBA'))
        rgb = patch[:,:,:3]
        sx0,sy0,sx1,sy1 = x0-roi[0],y0-roi[1],x1-roi[0],y1-roi[1]
        original = rgb[sy0:sy1,sx0:sx1]
        reference = np.median(original.reshape(-1,3),axis=0)
        delta = np.max(np.abs(rgb.astype(np.float32)-reference),axis=2)
        gray = cv2.cvtColor(rgb,cv2.COLOR_RGB2GRAY).astype(np.float32)
        gx = cv2.Sobel(gray,cv2.CV_32F,1,0,borderType=cv2.BORDER_REPLICATE)
        gy = cv2.Sobel(gray,cv2.CV_32F,0,1,borderType=cv2.BORDER_REPLICATE)
        flat = (delta<=10) & (np.maximum(np.abs(gx),np.abs(gy))<=16) & (patch[:,:,3]==255)
        _,labels = cv2.connectedComponents(flat.astype(np.uint8),connectivity=4)
        counts = np.bincount(labels[sy0:sy1,sx0:sx1].ravel())
        counts[0] = 0
        component = int(np.argmax(counts))
        if counts[component] < width*height*.85:
            return None
        unsafe = (labels!=component).astype(np.uint8)
        # Original pixels are already allocated to this OCR group. Only added
        # pixels must be uniformly safe; do not classify the entire image blank.
        unsafe[sy0:sy1,sx0:sx1] = 0
        integral = cv2.integral(unsafe)

        def is_safe(box):
            if any(self._intersects(box,other) for other in obstacles):
                return False
            a,b,c,d = box[0]-roi[0],box[1]-roi[1],box[2]-roi[0],box[3]-roi[1]
            return integral[d,c]-integral[b,c]-integral[d,a]+integral[b,a] == 0

        return self._fit_expanded_frame(source_box,text,draw,roi,is_safe)

    def _expand_over_background(self, image, source_box, text, obstacles, draw):
        """Last resort authorized to cover artwork, never other text or alpha.

        Search to image edges instead of the conservative flat-background ROI.
        Keep the original anchor inside the frame and prefer a readable, local
        frame over pushing the type to font_max across the whole image.
        """
        alpha = image.getchannel('A') if image.mode == 'RGBA' else None
        if alpha is not None and alpha.getextrema() == (255,255):
            alpha = None

        def is_safe(box):
            return (not any(self._intersects(box,other) for other in obstacles) and
                (alpha is None or alpha.crop(box).getextrema() == (255,255)))

        preferred_size = min(self.options.font_max,max(self.options.font_min,
            min(20,round((source_box[3]-source_box[1])*.65))))
        return self._fit_expanded_frame(source_box,text,draw,
            [0,0,image.width,image.height],is_safe,max_size=preferred_size)

    def _fit_expanded_frame(self, source_box, text, draw, roi, is_safe, *, max_size=None):
        x0,y0,x1,y1 = source_box
        width,height = x1-x0,y1-y0

        def dimensions(original,maximum):
            steps = (0,2,4,8,12,16,24,32,48,64,96,128,192,256,384,512,768,1024,maximum-original)
            return sorted({min(maximum,original+n) for n in steps if n>=0})

        def positions(lo,hi,extent,roi_lo,roi_hi):
            return {max(roi_lo,min(roi_hi-extent,int(start)))
                for start in ((lo+hi-extent)//2,lo,hi-extent)}

        candidates = set()
        for w in dimensions(width,roi[2]-roi[0]):
            for h in dimensions(height,roi[3]-roi[1]):
                if w==width and h==height:
                    continue
                for x in positions(x0,x1,w,roi[0],roi[2]):
                    for y in positions(y0,y1,h,roi[1],roi[3]):
                        box = (x,y,x+w,y+h)
                        if x<=x0 and y<=y0 and x+w>=x1 and y+h>=y1 and is_safe(box):
                            candidates.add(box)
        # Prefer readable type, then the least growth/drift, then fewer lines.
        ranked = sorted(candidates,key=lambda b:((b[2]-b[0])*(b[3]-b[1]),
            abs(b[0]+b[2]-x0-x1)+abs(b[1]+b[3]-y0-y1),b))
        if not ranked:
            return None
        for size in range(max_size or self.options.font_max,self.options.font_min-1,-1):
            font = ImageFont.truetype(str(self.font_path),size)
            spacing = max(0,min(self.options.line_spacing,size//4))
            wrapped_cache = {}
            fitting = []
            for box in ranked:
                w,h = box[2]-box[0]-2,box[3]-box[1]-2  # Raster safety padding.
                for wrap_width in dict.fromkeys((w,max(1,int(w*.9)),max(1,int(w*.8)))):
                    if wrap_width not in wrapped_cache:
                        wrapped = self._wrap(text,font,wrap_width,draw)
                        bbox = (draw.multiline_textbbox((0,0),wrapped,font=font,spacing=spacing,
                            align=self.options.alignment,stroke_width=self.options.stroke) if wrapped is not None else None)
                        wrapped_cache[wrap_width] = (wrapped,bbox)
                    wrapped,bbox = wrapped_cache[wrap_width]
                    if bbox is not None and bbox[2]-bbox[0]<=w and bbox[3]-bbox[1]<=h:
                        score = ((box[2]-box[0])*(box[3]-box[1]),
                            abs(box[0]+box[2]-x0-x1)+abs(box[1]+box[3]-y0-y1),wrapped.count('\n'),box)
                        fitting.append((score,box,(font,wrapped,spacing,bbox)))
            if fitting:
                _,box,fit = min(fitting,key=lambda entry:entry[0])
                return list(box),fit
        return None

    def _separate_sparse_corners(self, group, regions, translations, image_size, draw):
        """Recover only small corner collisions within the original OCR boxes.

        No expansion or text changes. Keep at least 85% of each box, move an
        edge at most 8px, and require every complete target to fit at font_min.
        Dense/valid groups never enter this fallback; complex overlaps fail.
        """
        indices = sorted(group['indices'])
        if not 2 <= len(indices) <= 8:
            return None
        originals = [[max(0, regions[i].box[0]), max(0, regions[i].box[1]),
                      min(image_size[0], regions[i].box[2]), min(image_size[1], regions[i].box[3])]
                     for i in indices]
        boxes = [box.copy() for box in originals]
        for i, a in enumerate(boxes):
            for j in range(i+1, len(boxes)):
                b = boxes[j]
                if not self._intersects(a, b):
                    continue
                cross_x = a[0] < b[0] < a[2] < b[2] or b[0] < a[0] < b[2] < a[2]
                cross_y = a[1] < b[1] < a[3] < b[3] or b[1] < a[1] < b[3] < a[3]
                overlap = (min(a[2], b[2])-max(a[0], b[0])) * (min(a[3], b[3])-max(a[1], b[1]))
                area_a, area_b = (a[2]-a[0])*(a[3]-a[1]), (b[2]-b[0])*(b[3]-b[1])
                if not (cross_x and cross_y) or overlap > .08*min(area_a, area_b):
                    return None
                candidates = []
                for n, other in ((i, b), (j, a)):
                    box, original = boxes[n], originals[n]
                    original_area = (original[2]-original[0])*(original[3]-original[1])
                    for axis in (0, 1):
                        candidate = box.copy()
                        edge = axis+2 if box[axis] < other[axis] else axis
                        candidate[edge] = other[axis] if edge == axis+2 else other[axis+2]
                        width, height = candidate[2]-candidate[0], candidate[3]-candidate[1]
                        loss = 1-width*height/original_area
                        if (width <= 0 or height <= 0 or loss > .15
                                or max(abs(x-y) for x, y in zip(candidate, original)) > 8
                                or self._intersects(candidate, other)):
                            continue
                        if self._fit_text(translations[indices[n]].strip(), width, height,
                                          draw, minimum_only=True) is not None:
                            candidates.append((loss, n, axis, candidate))
                if not candidates:
                    return None
                _, n, _, candidate = min(candidates)
                boxes[n][:] = candidate
        result = []
        for index, box, original in zip(indices, boxes, originals):
            if self._fit_text(translations[index].strip(), box[2]-box[0], box[3]-box[1],
                              draw, minimum_only=True) is None:
                return None
            item = dict(indices=[index], box=box)
            if box != original:
                item.update(source_box=original, layout_strategy='corner-overlap-trim')
            result.append(item)
        return result

    def _recover_sparse_bands(self, group, regions, image_size):
        """Keep dense row clusters; separate only small contacts between them."""
        if not 2<=len(group['indices'])<=8:
            return None
        bands = [dict(indices=[i],box=[max(0,regions[i].box[0]),max(0,regions[i].box[1]),
            min(image_size[0],regions[i].box[2]),min(image_size[1],regions[i].box[3])]) for i in group['indices']]
        changed = True
        while changed:
            changed = False
            for i,a in enumerate(bands):
                for j in range(i+1,len(bands)):
                    b=bands[j];x,y=a['box'],b['box']
                    overlap=max(0,min(x[2],y[2])-max(x[0],y[0]))*max(0,min(x[3],y[3])-max(x[1],y[1]))
                    smaller=min((x[2]-x[0])*(x[3]-x[1]),(y[2]-y[0])*(y[3]-y[1]))
                    if overlap>.08*smaller:
                        a['indices']+=b['indices']
                        a['box']=[min(x[0],y[0]),min(x[1],y[1]),max(x[2],y[2]),max(x[3],y[3])]
                        bands.pop(j);changed=True;break
                if changed:break
        if len(bands)<2:return None
        originals=[b['box'].copy() for b in bands]
        for i,a in enumerate(bands):
            for j in range(i+1,len(bands)):
                b=bands[j]
                if not self._intersects(a['box'],b['box']):continue
                x,y=a['box'],b['box']
                overlap=(min(x[2],y[2])-max(x[0],y[0]))*(min(x[3],y[3])-max(x[1],y[1]))
                if overlap>.08*min((x[2]-x[0])*(x[3]-x[1]),(y[2]-y[0])*(y[3]-y[1])):return None
                choices=[]
                for n,other in ((i,y),(j,x)):
                    box=bands[n]['box'];original=originals[n]
                    for axis in (0,1):
                        candidate=box.copy()
                        edge=axis+2 if box[axis]<other[axis] else axis
                        candidate[edge]=other[axis]-1 if edge==axis+2 else other[axis+2]+1
                        w,h=candidate[2]-candidate[0],candidate[3]-candidate[1]
                        loss=1-w*h/((original[2]-original[0])*(original[3]-original[1]))
                        if (w>0 and h>0 and loss<=.15 and
                            max(abs(v-u) for v,u in zip(candidate,original))<=8 and not self._intersects(candidate,other)):
                            choices.append((loss,n,axis,candidate))
                if not choices:
                    pair_choices=[]
                    orig_i,orig_j=originals[i],originals[j]
                    area_i=(orig_i[2]-orig_i[0])*(orig_i[3]-orig_i[1])
                    area_j=(orig_j[2]-orig_j[0])*(orig_j[3]-orig_j[1])
                    for axis in (0,1):
                        if x[axis]<y[axis] and x[axis+2]<y[axis+2]:
                            mid=(y[axis]+x[axis+2])//2
                            cand_i,cand_j=x.copy(),y.copy()
                            cand_i[axis+2],cand_j[axis]=mid,mid+1
                        elif y[axis]<x[axis] and y[axis+2]<x[axis+2]:
                            mid=(x[axis]+y[axis+2])//2
                            cand_i,cand_j=x.copy(),y.copy()
                            cand_j[axis+2],cand_i[axis]=mid,mid+1
                        else:
                            continue
                        wi,hi=cand_i[2]-cand_i[0],cand_i[3]-cand_i[1]
                        wj,hj=cand_j[2]-cand_j[0],cand_j[3]-cand_j[1]
                        if wi<=0 or hi<=0 or wj<=0 or hj<=0:continue
                        loss_i=1-wi*hi/area_i;loss_j=1-wj*hj/area_j
                        if (loss_i<=.15 and loss_j<=.15 and
                            max(abs(v-u) for v,u in zip(cand_i,orig_i))<=8 and
                            max(abs(v-u) for v,u in zip(cand_j,orig_j))<=8 and
                            not self._intersects(cand_i,cand_j)):
                            pair_choices.append((loss_i+loss_j,axis,cand_i,cand_j))
                    if not pair_choices:return None
                    _,_,cand_i,cand_j=min(pair_choices)
                    bands[i]['box'],bands[j]['box']=cand_i,cand_j
                else:
                    _,n,_,candidate=min(choices);bands[n]['box']=candidate
        if any(self._intersects(a['box'],b['box']) for i,a in enumerate(bands) for b in bands[i+1:]):return None
        for band,original in zip(bands,originals):
            band.update(source_box=original,layout_strategy='sparse-band-separation')
        return bands

    def _separate_bubble_from_outside(self, group, regions, region_bubbles, image_size):
        """Decouple a speech-bubble group from an outside/border label touching its corner."""
        indices = sorted(group['indices'])
        panel_counts = {}
        for i in indices:
            if region_bubbles[i] is not None:
                panel_counts[region_bubbles[i]] = panel_counts.get(region_bubbles[i], 0) + 1
        if not panel_counts:
            return None
        panel = max(panel_counts, key=panel_counts.get)
        inside = [i for i in indices if region_bubbles[i] == panel]
        outside = [i for i in indices if region_bubbles[i] != panel]
        if not inside or not outside:
            return None

        def union_box(member_indices):
            xs0 = [max(0, regions[i].box[0]) for i in member_indices]
            ys0 = [max(0, regions[i].box[1]) for i in member_indices]
            xs1 = [min(image_size[0], regions[i].box[2]) for i in member_indices]
            ys1 = [min(image_size[1], regions[i].box[3]) for i in member_indices]
            return [min(xs0), min(ys0), max(xs1), max(ys1)]

        box_in = union_box(inside)
        box_out = union_box(outside)
        if not self._intersects(box_in, box_out):
            return [dict(indices=inside, box=box_in), dict(indices=outside, box=box_out)]
        area_in = (box_in[2]-box_in[0]) * (box_in[3]-box_in[1])
        area_out = (box_out[2]-box_out[0]) * (box_out[3]-box_out[1])
        if area_in <= 0 or area_out <= 0:
            return None
        overlap = (min(box_in[2], box_out[2])-max(box_in[0], box_out[0])) * (
            min(box_in[3], box_out[3])-max(box_in[1], box_out[1]))
        if overlap > .15 * area_in:
            return None
        options = []
        for target_is_in, box, other, area in ((True, box_in, box_out, area_in), (False, box_out, box_in, area_out)):
            for axis in (0, 1):
                cand = box.copy()
                edge = axis + 2 if box[axis] < other[axis] else axis
                cand[edge] = other[axis] - 1 if edge == axis + 2 else other[axis + 2] + 1
                w, h = cand[2] - cand[0], cand[3] - cand[1]
                if w <= 0 or h <= 0:
                    continue
                loss = 1 - (w * h) / area
                if loss <= .15 and not self._intersects(cand, other):
                    options.append((loss, target_is_in, cand))
        if not options:
            return None
        _, target_is_in, trimmed = min(options)
        final_in = trimmed if target_is_in else box_in
        final_out = box_out if target_is_in else trimmed
        if len(inside) > 1:
            occ_in = sum(
                max(0, min(final_in[2], regions[i].box[2]) - max(final_in[0], regions[i].box[0])) *
                max(0, min(final_in[3], regions[i].box[3]) - max(final_in[1], regions[i].box[1]))
                for i in inside
            )
            if occ_in < (final_in[2]-final_in[0]) * (final_in[3]-final_in[1]) * .6:
                return None
        in_entry = dict(indices=inside, box=final_in)
        out_entry = dict(indices=outside, box=final_out)
        if final_in != box_in:
            in_entry.update(source_box=box_in, layout_strategy='sparse-band-separation')
        if final_out != box_out:
            out_entry.update(source_box=box_out, layout_strategy='sparse-band-separation')
        return [in_entry, out_entry]

    def _join_compact_label_rows(self, groups, translations, draw):
        """Join adjacent tiny label rows when a row cannot fit even font_min."""
        groups=[dict(g,indices=list(g['indices']),box=list(g['box'])) for g in groups]
        ascent,descent=ImageFont.truetype(str(self.font_path),self.options.font_min).getmetrics()
        minimum_line_height=ascent+descent+2*self.options.stroke
        changed=True
        while changed:
            changed=False
            for i,a in enumerate(groups):
                for j in range(i+1,len(groups)):
                    b=groups[j];x,y=a['box'],b['box']
                    if not all(0<box[2]-box[0]<=256 and 0<box[3]-box[1]<=24 for box in (x,y)):continue
                    if min(x[3]-x[1],y[3]-y[1])>=minimum_line_height:continue
                    overlap=min(x[2],y[2])-max(x[0],y[0])
                    gap=max(x[1],y[1])-min(x[3],y[3])
                    if not (0<=gap<=2 and overlap>=.6*min(x[2]-x[0],y[2]-y[0])):continue
                    if all(self._fit_text('  '.join(translations[k].strip() for k in g['indices']),
                        g['box'][2]-g['box'][0],g['box'][3]-g['box'][1],draw,minimum_only=True) is not None for g in (a,b)):continue
                    union=[min(x[0],y[0]),min(x[1],y[1]),max(x[2],y[2]),max(x[3],y[3])]
                    if any(self._intersects(union,g['box']) for k,g in enumerate(groups) if k not in (i,j)):continue
                    a.update(indices=a['indices']+b['indices'],box=union,source_box=union.copy(),layout_strategy='compact-label-rows')
                    groups.pop(j);changed=True;break
                if changed:break
        return groups

    def plan_layout(self, image_size, regions, translations, *, image=None, protected_regions=(),
                    tolerated: list[int] | None = None, source_image: Image.Image | None = None):
        """Resolve intersecting OCR boxes before drawing any text.

        Close groups over their union rectangle so a merged group cannot cover
        another region. Flow each distinct translation exactly once within that
        existing text band first, preserving IDs/text upstream. Failed fits may
        expand over background, reserving other OCR/protected/planned frames.
        With ``tolerated`` given, a group made only of small/short regions that
        cannot be laid out is skipped (indices appended) instead of failing the
        page; the caller must restore its source pixels.
        """
        first_tolerated_error = None

        def tolerate(indices, message, code):
            nonlocal first_tolerated_error
            if tolerated is None or not all(is_tolerated_region(regions[i], image_size) for i in indices):
                raise TextLayoutError(message, code)
            tolerated.extend(indices)
            tolerated.extend(i for i, original in duplicates.items() if original in indices)
            if first_tolerated_error is None:
                first_tolerated_error = TextLayoutError(message, code)

        if len(regions) != len(translations):
            raise ValueError('Số vùng OCR không khớp số bản dịch')
        draw = ImageDraw.Draw(Image.new('RGB',(1,1)))
        groups = []
        duplicates = {}
        seen = {}
        for index,(region,text) in enumerate(zip(regions,translations)):
            if not text.strip():
                raise TextLayoutError('LAYOUT_UNFIT: bản dịch rỗng; không xuất ảnh đã xóa chữ', 'EMPTY_TRANSLATION')
            x0, y0, x1, y1 = region.box
            x0, y0 = max(0, x0), max(0, y0)
            x1, y1 = min(image_size[0], x1), min(image_size[1], y1)
            if x1 <= x0 or y1 <= y0:
                raise TextLayoutError('LAYOUT_UNFIT: vùng chữ nằm ngoài ảnh hoặc không có diện tích', 'INVALID_OCR_BOX')
            key = (tuple(tuple(point) for point in region.polygon),region.text,text)
            if region.text and key in seen:
                duplicates[index] = seen[key]
                continue
            seen[key] = index
            groups.append({'indices':[index],'box':[x0,y0,x1,y1]})
        changed = True
        while changed:
            changed = False
            for i in range(len(groups)):
                for j in range(i+1,len(groups)):
                    a,b = groups[i],groups[j]
                    if self._intersects(a['box'],b['box']):
                        x,y = a['box'],b['box']
                        a['box'] = [min(x[0],y[0]),min(x[1],y[1]),max(x[2],y[2]),max(x[3],y[3])]
                        a['indices'] += b['indices']
                        groups.pop(j)
                        changed = True
                        break
                if changed:
                    break
        if image is not None and image.size != tuple(image_size):
            raise ValueError('Kích thước ảnh kiểm tra layout không khớp')
        bubble_ref = source_image if (source_image is not None and source_image.size == tuple(image_size)) else image
        region_bubbles = (_associate_flat_light_bubbles(
            regions, _flat_light_bubble_bounds(np.array(bubble_ref.convert('RGB')), regions))
                          if bubble_ref is not None else [None] * len(regions))
        # Only groups that would previously fail the sparse-area guard may be
        # separated. Do not change existing accepted dense-group layouts.
        resolved = []
        for group in groups:
            indices = group['indices']
            x0,y0,x1,y1 = group['box']
            occupied = sum(max(0,min(image_size[0],regions[i].box[2])-max(0,regions[i].box[0])) *
                           max(0,min(image_size[1],regions[i].box[3])-max(0,regions[i].box[1])) for i in indices)
            if len(indices) > 1 and occupied < (x1-x0)*(y1-y0)*.6:
                separated = self._separate_sparse_corners(group, regions, translations, image_size, draw)
                if separated is None and image is not None:
                    separated = self._recover_sparse_bands(group,regions,image_size)
                if separated is None and image is not None:
                    separated = self._separate_bubble_from_outside(group, regions, region_bubbles, image_size)
                if separated is None:
                    tolerate(indices, 'LAYOUT_UNFIT: nhóm box tạo vùng trống quá lớn; không mở chữ qua vùng hình quan trọng',
                             'SPARSE_OVERLAPPING_BOXES')
                    # A tolerated sparse group keeps its source pixels; its union
                    # still reserves space so other text is not drawn over it.
                    protected_regions = list(protected_regions)+[list(group['box'])]
                    continue
                resolved.extend(separated)
            else:
                resolved.append(group)
        groups = resolved
        if image is not None:
            groups=self._join_compact_label_rows(groups,translations,draw)
        protected_boxes = [list(r.box) if hasattr(r,'box') else list(r) for r in protected_regions]
        constrained_bounds = {}
        expanded_panel_bounds = {}
        group_panels = {}
        panel_outlines = {}
        if image is not None:
            # Real shape of every detected bubble plus a few pixels of outline,
            # so an expanded frame does not spill into a neighbouring bubble.
            panel_outlines = {panel: cv2.dilate(interior.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
                              for panel, interior in _bubble_interior_masks(
                                  np.array(bubble_ref.convert('RGB')), region_bubbles).items()}
            # Give each text group its own vertical lane inside a shared panel.
            # This keeps longer translations away from neighboring dialogue.
            by_panel = {}
            for group in groups:
                member_bounds = [region_bubbles[i] for i in group['indices']]
                if member_bounds and all(bound is not None for bound in member_bounds) and all(
                        bound == member_bounds[0] for bound in member_bounds):
                    by_panel.setdefault(member_bounds[0], []).append(group)
                    group_panels[id(group)] = member_bounds[0]
            for panel, panel_groups in by_panel.items():
                ordered = sorted(panel_groups, key=lambda item: (item['box'][1], item['box'][0]))
                panel_width, panel_height = panel[2]-panel[0], panel[3]-panel[1]
                center_x, center_y = (panel[0]+panel[2])/2, (panel[1]+panel[3])/2
                expanded_panel = (
                    max(0, math.floor(center_x-panel_width*.75)),
                    max(0, math.floor(center_y-panel_height*.75)),
                    min(image_size[0], math.ceil(center_x+panel_width*.75)),
                    min(image_size[1], math.ceil(center_y+panel_height*.75)))
                for position, group in enumerate(ordered):
                    sx0, sy0, sx1, sy1 = group['box']
                    source_boxes = [regions[i].box for i in group['indices']]
                    source_left = min(box[0] for box in source_boxes)
                    source_right = max(box[2] for box in source_boxes)
                    source_center = (source_left + source_right) / 2
                    source_width = source_right - source_left
                    source_top = min(box[1] for box in source_boxes)
                    source_bottom = max(box[3] for box in source_boxes)
                    # Reflow may use the vertical space between neighboring
                    # source lines, but must not drift into the curved cap or
                    # tail of the bubble where the rectangular bounds include
                    # artwork outside the white interior.
                    top = max(panel[1]+5, source_top-4)
                    bottom = min(panel[3]-5, source_bottom+4)
                    for pb in protected_boxes:
                        px0, py0, px1, py1 = pb[0]-1, pb[1]-1, pb[2]+1, pb[3]+1
                        if px0 < panel[2] and px1 > panel[0]:
                            if py0 >= source_bottom:
                                bottom = min(bottom, py0)
                            if py1 <= source_top:
                                top = max(top, py1)
                    if position:
                        previous = ordered[position-1]['box']
                        boundary = (previous[3]+sy0)//2
                        top = max(top, boundary)
                    if position+1 < len(ordered):
                        following = ordered[position+1]['box']
                        boundary = (sy1+following[1])//2
                        bottom = min(bottom, boundary)
                    if (source_width > 0 and source_top >= top and
                            source_bottom <= bottom and top < bottom):
                        # Keep the first reflow close to the source text's
                        # measured width so text stays inside curved bubbles.
                        # A second pass may widen this lane, but never beyond
                        # 1.5x the source text width or the detected panel.
                        safe_width = min(panel_width, source_width)
                        safe_left = max(panel[0]+1, math.floor(source_center-safe_width/2))
                        safe_right = min(panel[2]-1, safe_left+safe_width)
                        constrained_bounds[id(group)] = (safe_left,top,safe_right,bottom)
                        if len(ordered) == 1:
                            expanded_panel_bounds[id(group)] = expanded_panel
                        else:
                            expanded_width = min(panel_width, math.ceil(source_width*1.5))
                            expanded_left = max(panel[0]+1, math.floor(source_center-expanded_width/2))
                            expanded_right = min(panel[2]-1, expanded_left+expanded_width)
                            expanded_panel_bounds[id(group)] = (
                                expanded_left,top,expanded_right,bottom)
        plans = []
        for group in groups:
            indices = sorted(group['indices'])
            text = '  '.join(translations[index].strip() for index in indices)
            x0,y0,x1,y1 = group['box']
            width, height = x1-x0, y1-y0
            local_expansion = False
            background_expansion = False
            two_line_expansion = False
            structure_expansion = False
            bubble_bounded = False
            bubble_expanded = False
            bubble_bounds = constrained_bounds.get(id(group))
            source_lines = self._source_line_count([regions[i] for i in indices])
            fit = self._fit_text(text, width, height, draw)
            blockers = ([other['box'] for other in groups if other is not group]+protected_boxes+
                [p['box'] for p in plans])
            blockers = [[b[0]-1,b[1]-1,b[2]+1,b[3]+1] for b in blockers]
            if image is not None and (fit is None or len(fit[1].splitlines())!=source_lines or fit[0].size<self.options.font_max):
                expanded = self._expand_source_structure(image,group['box'],text,source_lines,blockers,draw)
                if expanded is not None and (fit is None or len(fit[1].splitlines())!=source_lines or expanded[1][0].size>fit[0].size):
                    (x0,y0,x1,y1),fit = expanded
                    width,height = x1-x0,y1-y0
                    local_expansion = structure_expansion = True
            if not structure_expansion and image is not None and fit is None:
                expanded = self._expand_two_lines(image,group['box'],text,blockers,draw,
                    above_size=fit[0].size if fit is not None else 0)
                if expanded is not None:
                    (x0,y0,x1,y1),fit = expanded
                    width,height = x1-x0,y1-y0
                    local_expansion = two_line_expansion = True
            if fit is None:
                # A small unchanged Latin identifier can be wider than its tight
                # OCR box at the configured minimum. Add only local horizontal
                # room; never expand dialogue, merge distant boxes or shrink type.
                literal = regions[indices[0]].text.strip() if len(indices) == 1 else ''
                if (len(indices) == 1 and height <= 24 and text == literal and
                        re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._:/@+\-]{0,127}', literal)):
                    font = ImageFont.truetype(str(self.font_path), self.options.font_min)
                    spacing = max(0, min(self.options.line_spacing, font.size // 4))
                    bbox = draw.multiline_textbbox((0,0), text, font=font, spacing=spacing,
                        align=self.options.alignment, stroke_width=self.options.stroke)
                    required = max(math.ceil(bbox[2]-bbox[0]), math.ceil(draw.textlength(text,font=font)+2*self.options.stroke))
                    padding = max(0,math.ceil((required-width)/2))
                    candidate = [max(0,x0-padding),y0,min(image_size[0],x1+padding),y1]
                    if (padding <= min(16,math.ceil(height*.75)) and required <= candidate[2]-candidate[0]
                            and bbox[3]-bbox[1] <= height and not any(
                                other is not group and self._intersects(candidate,other['box']) for other in groups)):
                        x0,y0,x1,y1 = candidate; width,height = x1-x0,y1-y0
                        fit = font,text,spacing,bbox
                if fit is None:
                    fit = self._fit_text(text,width,height,draw,alternate_wrap=True)
                if fit is None and image is not None:
                    expanded = self._expand_on_flat_background(image,group['box'],text,blockers,draw)
                    if expanded is None:
                        expanded = self._expand_over_background(image,group['box'],text,blockers,draw)
                        background_expansion = expanded is not None
                    if expanded is not None:
                        (x0,y0,x1,y1),fit = expanded
                        width,height = x1-x0,y1-y0
                        local_expansion = True
                # Small source credits and watermarks are commonly placed on
                # the outer edge of manga pages. Their Vietnamese wording can
                # be much longer than the original glyphs, while expanding
                # inward would cover artwork. Permit a smaller readable label
                # only for these narrow edge boxes; dialogue keeps font_min.
                if fit is None and image is not None and len(indices) == 1:
                    source_box = regions[indices[0]].box
                    edge_distance = min(source_box[0], source_box[1],
                        image_size[0]-source_box[2], image_size[1]-source_box[3])
                    if edge_distance <= 36 and width <= 180 and height <= 36:
                        configured_min = self.options.font_min
                        try:
                            self.options.font_min = min(configured_min, 6)
                            fit = self._fit_text(text, width, height, draw)
                        finally:
                            self.options.font_min = configured_min
                        if fit is not None:
                            local_expansion = False
            # Expansion heuristics optimize row count and font size, which can
            # send translated dialogue across a speech-bubble edge. Reflow in
            # the detected panel first. If needed, allow a centered frame up to
            # 1.5x the panel dimensions, split at neighboring dialogue lanes.
            # Keep the original panel fit whenever it can hold the full text.
            if bubble_bounds is not None:
                inner = bubble_bounds
                protected_blockers = [[b[0]-1,b[1]-1,b[2]+1,b[3]+1] for b in protected_boxes]
                inner_fit = (None if any(self._intersects(inner,b) for b in protected_blockers) else
                             self._fit_text(text,inner[2]-inner[0],inner[3]-inner[1],draw,alternate_wrap=True))
                own_panel = group_panels.get(id(group))
                other_panels = [(panel, interior) for panel, interior in panel_outlines.items()
                                if panel != own_panel]
                readable = max(self.options.font_min, READABLE_FONT_SIZE)
                expanded, expanded_fit = None, None
                if inner_fit is not None and inner_fit[0].size < readable:
                    # Long Vietnamese would only fit the lane below readable
                    # size: prefer the 1.5x frame at readable type, if safe.
                    expanded, expanded_fit = self._fit_expanded_panel(
                        text, inner, expanded_panel_bounds.get(id(group)), draw, blockers, other_panels,
                        minimum=readable)
                if expanded_fit is None and inner_fit is not None:
                    x0,y0,x1,y1 = inner
                    width,height = x1-x0,y1-y0
                    fit = inner_fit
                    bubble_bounded = True
                else:
                    if expanded_fit is None:
                        expanded, expanded_fit = self._fit_expanded_panel(
                            text, inner, expanded_panel_bounds.get(id(group)), draw, blockers, other_panels)
                    if expanded_fit is not None:
                        x0,y0,x1,y1 = expanded
                        width,height = x1-x0,y1-y0
                        fit = expanded_fit
                        bubble_bounded = True
                        bubble_expanded = True
                    elif (fit is not None and (x0 < inner[0] or y0 < inner[1] or
                            x1 > inner[2] or y1 > inner[3])):
                        # Do not silently keep an earlier artwork-spanning
                        # expansion when neither safe bubble lane can hold it.
                        fit = None
            if fit is None:
                tolerate(indices, f'LAYOUT_UNFIT: bản dịch nhóm {indices} không vừa ({width}×{height}px) ở cỡ tối thiểu {self.options.font_min}; không cắt nội dung hoặc vẽ chồng.',
                         'TRANSLATION_DOES_NOT_FIT')
                continue
            font, wrapped, spacing, bbox = fit
            pad = 1 if local_expansion else 0
            x = x0 + pad - bbox[0] + ((width-2*pad-(bbox[2]-bbox[0]))/2 if self.options.alignment == 'center' else 0)
            y = y0 + pad - bbox[1] + (height-2*pad-(bbox[3]-bbox[1]))/2
            if ''.join(wrapped.split()) != ''.join(text.split()):
                raise TextLayoutError('LAYOUT_UNFIT: word wrap làm thay đổi nội dung', 'WRAP_CHANGED_CONTENT')
            plans.append(dict(region_indices=indices, duplicate_indices=[i for i,v in duplicates.items() if v in indices],
                box=[x0,y0,x1,y1],paint_box=[x+bbox[0],y+bbox[1],x+bbox[2],y+bbox[3]],
                text=text,wrapped=wrapped,font_size=font.size,spacing=spacing,origin=[x,y]))
            plans[-1].update(source_line_count=source_lines,
                structure_preserved=len(wrapped.splitlines())==source_lines)
            if 'layout_strategy' in group:
                plans[-1].update(source_box=group['source_box'], layout_strategy=group['layout_strategy'])
            if bubble_bounded:
                plans[-1].update(source_box=group['box'],layout_strategy=
                    'speech-panel-expanded-wrap' if bubble_expanded
                    else 'speech-panel-bounded-wrap')
            elif [x0,y0,x1,y1] != group['box']:
                plans[-1].update(source_box=group['box'],layout_strategy=
                    'source-structure-horizontal' if structure_expansion else
                    'two-line-font-height' if two_line_expansion else
                    'background-overlap-wrap' if background_expansion else
                    'local-flat-background-wrap' if local_expansion else 'verbatim-ascii-local-padding')
        for i,plan in enumerate(plans):
            if any(self._intersects(plan['paint_box'],p['paint_box']) for p in plans[i+1:]):
                raise TextLayoutError('LAYOUT_UNFIT: vùng đặt chữ giao nhau sau bố trí', 'FINAL_LAYOUT_COLLISION')
        if first_tolerated_error is not None and not plans:
            # Nothing would be translated: keep the existing whole-page fallback.
            raise first_tolerated_error
        return plans

    def _fit_expanded_panel(self, text, inner, expanded, draw, avoid, other_panels, *, minimum=None):
        """Grow from the panel lane toward the 1.5x frame, stopping before others.

        Text may leave its own bubble (allowed by the user), but never cover
        another group's text, a preserved region, a planned frame or another
        speech bubble (its real interior plus outline, see ``other_panels``).
        Each edge grows independently so the frame can move away from an
        obstacle on one side; larger safe frames are tried first.
        """
        if expanded is None:
            return None, None
        steps = (1, .5, 0)
        candidates = set()
        for left in steps:
            for top in steps:
                for right in steps:
                    for bottom in steps:
                        if left == top == right == bottom == 0:
                            continue
                        candidates.add((round(inner[0]+(expanded[0]-inner[0])*left),
                                        round(inner[1]+(expanded[1]-inner[1])*top),
                                        round(inner[2]+(expanded[2]-inner[2])*right),
                                        round(inner[3]+(expanded[3]-inner[3])*bottom)))
        ranked = sorted(candidates, key=lambda box: (-(box[2]-box[0])*(box[3]-box[1]), box))
        for candidate in ranked:
            if candidate[2] <= candidate[0] or candidate[3] <= candidate[1]:
                continue
            if any(self._intersects(candidate, other) for other in avoid):
                continue
            if any(self._covers_panel(candidate, panel, interior) for panel, interior in other_panels):
                continue
            candidate_fit = self._fit_text(text, candidate[2]-candidate[0], candidate[3]-candidate[1],
                                           draw, alternate_wrap=True, minimum=minimum)
            if candidate_fit is not None:
                return list(candidate), candidate_fit
        return None, None

    @staticmethod
    def _covers_panel(box, panel, interior):
        x0, y0 = max(box[0], panel[0]), max(box[1], panel[1])
        x1, y1 = min(box[2], panel[2]), min(box[3], panel[3])
        if x1 <= x0 or y1 <= y0:
            return False
        return bool(np.any(interior[y0-panel[1]:y1-panel[1], x0-panel[0]:x1-panel[0]]))

    def render(self, image: Image.Image, regions: list[OCRResult], translations: list[str], *, protected_regions=(),
               source_image: Image.Image | None = None) -> Image.Image:
        """Draw translations. With ``source_image`` (the pre-erase page), small or
        short groups that cannot be laid out keep their source pixels and are
        listed in ``skipped_regions`` instead of failing the whole page."""
        self.last_layout = []
        self.skipped_regions = []
        tolerated = [] if source_image is not None else None
        plans = self.plan_layout(image.size,regions,translations,image=image,protected_regions=protected_regions,
                                 tolerated=tolerated,source_image=source_image)
        if tolerated:
            self.skipped_regions = sorted(set(tolerated))
            keep = [i for i in range(len(regions)) if i not in self.skipped_regions]
            image = restore_regions(image, source_image, regions, self.skipped_regions, keep,
                                    self.options.mask_expand)
        output = image.copy()
        draw = ImageDraw.Draw(output)
        for plan in plans:
            font = ImageFont.truetype(str(self.font_path),plan['font_size'])
            clipped = plan.get('layout_strategy') in ('local-flat-background-wrap','background-overlap-wrap','two-line-font-height','source-structure-horizontal','speech-panel-bounded-wrap','speech-panel-expanded-wrap')
            tile = output.crop(tuple(plan['box'])) if clipped else None
            painter = ImageDraw.Draw(tile) if clipped else draw
            origin = (plan['origin'][0]-plan['box'][0],plan['origin'][1]-plan['box'][1]) if clipped else tuple(plan['origin'])
            painter.multiline_text(origin,plan['wrapped'],font=font,fill=self.options.foreground,
                spacing=plan['spacing'],align=self.options.alignment,stroke_width=self.options.stroke,
                stroke_fill='white' if self.options.foreground == 'black' else 'black')
            if clipped:
                output.paste(tile,tuple(plan['box'][:2]))
        self.last_layout = plans
        if image.mode == 'RGBA':
            output.putalpha(image.getchannel('A'))
        return output


def atomic_save(image: Image.Image, destination: Path, quality: int = 95, *, overwrite: bool = True,
                before_publish=None) -> list[str]:
    destination.parent.mkdir(parents=True, exist_ok=True)
    formats = {'.jpg': 'JPEG', '.jpeg': 'JPEG', '.png': 'PNG', '.webp': 'WEBP', '.bmp': 'BMP'}
    fmt = formats[destination.suffix.lower()]
    warnings = []
    if image.mode == 'RGBA' and fmt in ('JPEG', 'BMP'):
        background = Image.new('RGB', image.size, 'white')
        background.paste(image, mask=image.getchannel('A'))
        image = background
        warnings.append('JPEG/BMP không giữ alpha; đã ghép lên nền trắng. Chọn PNG/WEBP để giữ alpha.')
    handle, temp_name = tempfile.mkstemp(prefix='.itvn-', suffix=destination.suffix, dir=destination.parent)
    os.close(handle)
    temp = Path(temp_name)
    try:
        kwargs = {'quality': quality} if fmt in ('JPEG', 'WEBP') else {}
        if fmt == 'JPEG':
            kwargs['subsampling'] = 0
        image.save(temp, format=fmt, **kwargs)
        with Image.open(temp) as check:
            check.load()
            if check.size != image.size:
                raise IOError('Ảnh xuất không đúng độ phân giải')
        if before_publish:
            before_publish(temp)
        if overwrite:
            os.replace(temp, destination)
        elif os.name == 'nt':
            os.rename(temp, destination)
        else:
            os.link(temp, destination)
    finally:
        temp.unlink(missing_ok=True)
    return warnings
