"""1 FPS 720p local ring buffer, timestamp alignment, minimap cropper, and demo frame renderer."""

from lolmate.capture.ring_buffer import (
    CapturedFrame,
    FrameRingBuffer,
    capture_screen_720p_jpeg,
    crop_minimap,
    render_synthetic_frame,
)

__all__ = [
    "CapturedFrame",
    "FrameRingBuffer",
    "capture_screen_720p_jpeg",
    "crop_minimap",
    "render_synthetic_frame",
]
