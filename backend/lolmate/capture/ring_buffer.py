"""Lightweight 1 FPS 720p JPEG ring buffer with auto-cleanup and minimap cropping."""

from collections import deque
from collections.abc import Callable
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw

from lolmate.config import MinimapSide

TARGET_WIDTH = 1280
TARGET_HEIGHT = 720
SR_MAP_MAX = 14870


@dataclass(frozen=True)
class CapturedFrame:
    epoch_ms: int
    path: Path


def compress_to_720p_jpeg(img: Image.Image, quality: int = 72) -> bytes:
    """Resize an image to 1280x720 RGB and encode as compact JPEG bytes."""
    rgb = img.convert("RGB")
    if rgb.size != (TARGET_WIDTH, TARGET_HEIGHT):
        rgb = rgb.resize((TARGET_WIDTH, TARGET_HEIGHT), Image.Resampling.BILINEAR)
    buf = BytesIO()
    rgb.save(buf, format="JPEG", quality=quality, optimize=True)
    return buf.getvalue()


def capture_screen_720p_jpeg(monitor_index: int = 1, quality: int = 72) -> bytes:
    """Capture a single 720p JPEG frame from the local display using mss (zero overlays)."""
    import mss

    with mss.mss() as sct:
        monitors = sct.monitors
        idx = monitor_index if 0 <= monitor_index < len(monitors) else 0
        shot = sct.grab(monitors[idx])
        img = Image.frombytes("RGB", shot.size, shot.rgb)
    return compress_to_720p_jpeg(img, quality=quality)


def crop_minimap(
    frame_jpeg: bytes,
    side: MinimapSide = "right",
    minimap_ratio: float = 0.25,
    zoom_size: int = 320,
) -> bytes:
    """Crop the League minimap corner (bottom-right or flipped bottom-left) and zoom cleanly."""
    if not frame_jpeg:
        raise ValueError("Empty frame bytes cannot be cropped.")
    with Image.open(BytesIO(frame_jpeg)) as img:
        w, h = img.size
        if w < 16 or h < 16:
            raise ValueError(f"Frame dimensions too small for minimap crop: {w}x{h}")

        ratio = max(0.12, min(0.45, minimap_ratio))
        side_px = max(16, int(min(w, h) * ratio))
        top = max(0, h - side_px)
        if side == "left":
            box = (0, top, min(w, side_px), h)
        else:
            box = (max(0, w - side_px), top, w, h)

        cropped = img.crop(box).convert("RGB")
        zoomed = cropped.resize((zoom_size, zoom_size), Image.Resampling.BILINEAR)
        buf = BytesIO()
        zoomed.save(buf, format="JPEG", quality=82)
        return buf.getvalue()


def render_synthetic_frame(
    title: str,
    timestamp_label: str,
    x: int = 7400,
    y: int = 7400,
    symbol: str = "?",
    minimap_side: MinimapSide = "right",
) -> bytes:
    """Render a deterministic 1280x720 synthetic League-style frame for demo mode and tests."""
    img = Image.new("RGB", (TARGET_WIDTH, TARGET_HEIGHT), color=(15, 23, 42))
    draw = ImageDraw.Draw(img)

    # Stylized Summoner's Rift viewport backdrop (lane diagonal + river)
    draw.rectangle([40, 40, TARGET_WIDTH - 40, TARGET_HEIGHT - 40], outline=(51, 65, 85), width=2)
    draw.line([(120, 620), (1160, 100)], fill=(30, 58, 95), width=24)
    draw.line([(200, 120), (1080, 600)], fill=(20, 83, 110), width=14)

    # Top-center HUD bar (timestamp & moment symbol)
    accent = (
        (244, 63, 94) if symbol == "??" else (245, 158, 11) if symbol == "?" else (16, 185, 129)
    )
    draw.rounded_rectangle(
        [420, 24, 860, 84], radius=12, fill=(15, 23, 42), outline=accent, width=3
    )
    draw.text((445, 42), f"[{symbol}] {timestamp_label}  {title[:28]}", fill=(241, 245, 249))

    # Bottom-center HP / Mana HUD bar
    draw.rounded_rectangle(
        [440, 628, 840, 696], radius=10, fill=(30, 41, 59), outline=(71, 85, 105), width=2
    )
    draw.rectangle([460, 646, 780, 662], fill=(34, 197, 94))
    draw.rectangle([460, 668, 740, 680], fill=(59, 130, 246))

    # Minimap square (bottom-right or flipped bottom-left)
    mm_size = int(TARGET_HEIGHT * 0.25)  # 180x180
    mm_x0 = 0 if minimap_side == "left" else TARGET_WIDTH - mm_size
    mm_y0 = TARGET_HEIGHT - mm_size
    mm_x1 = mm_x0 + mm_size
    mm_y1 = TARGET_HEIGHT

    draw.rectangle(
        [mm_x0, mm_y0, mm_x1, mm_y1], fill=(12, 26, 36), outline=(148, 163, 184), width=3
    )
    # River diagonal + lanes on minimap
    draw.line([(mm_x0 + 18, mm_y0 + 18), (mm_x1 - 18, mm_y1 - 18)], fill=(30, 90, 120), width=6)
    draw.line([(mm_x0 + 18, mm_y1 - 18), (mm_x1 - 18, mm_y0 + 18)], fill=(51, 65, 85), width=4)
    # Dragon & Baron pit markers
    draw.ellipse(
        [
            mm_x0 + int(mm_size * 0.63),
            mm_y0 + int(mm_size * 0.67),
            mm_x0 + int(mm_size * 0.71),
            mm_y0 + int(mm_size * 0.75),
        ],
        fill=(234, 179, 8),
    )
    draw.ellipse(
        [
            mm_x0 + int(mm_size * 0.29),
            mm_y0 + int(mm_size * 0.25),
            mm_x0 + int(mm_size * 0.37),
            mm_y0 + int(mm_size * 0.33),
        ],
        fill=(168, 85, 247),
    )

    # Player position marker mapped from SR coordinates (0..14870)
    nx = max(0.05, min(0.95, x / SR_MAP_MAX))
    ny = max(0.05, min(0.95, 1.0 - (y / SR_MAP_MAX)))
    px = mm_x0 + int(nx * mm_size)
    py = mm_y0 + int(ny * mm_size)
    draw.ellipse([px - 7, py - 7, px + 7, py + 7], fill=accent, outline=(255, 255, 255), width=2)

    return compress_to_720p_jpeg(img, quality=78)


class FrameRingBuffer:
    """Bounded local 1 FPS 720p JPEG ring buffer with automatic post-review cleanup."""

    def __init__(
        self,
        storage_dir: Path,
        max_frames: int = 3600,
        grab_fn: Callable[[], bytes] | None = None,
    ) -> None:
        if max_frames < 1:
            raise ValueError("max_frames must be >= 1")
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.max_frames = max_frames
        self._grab_fn = grab_fn or capture_screen_720p_jpeg
        self._frames: deque[CapturedFrame] = deque()

    def __len__(self) -> int:
        return len(self._frames)

    def push_frame(self, epoch_ms: int, jpeg_bytes: bytes) -> CapturedFrame:
        """Store a single 720p JPEG frame and evict oldest frames beyond max_frames."""
        if not jpeg_bytes:
            raise ValueError("jpeg_bytes must not be empty")
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        frame_path = self.storage_dir / f"frame_{epoch_ms}.jpg"
        frame_path.write_bytes(jpeg_bytes)

        entry = CapturedFrame(epoch_ms=epoch_ms, path=frame_path)
        self._frames.append(entry)

        while len(self._frames) > self.max_frames:
            evicted = self._frames.popleft()
            evicted.path.unlink(missing_ok=True)

        return entry

    def capture_once(self, epoch_ms: int) -> CapturedFrame:
        """Capture one frame using the configured grabber and store it in the ring buffer."""
        jpeg_bytes = self._grab_fn()
        return self.push_frame(epoch_ms=epoch_ms, jpeg_bytes=jpeg_bytes)

    def find_nearest_frame(
        self,
        target_game_ms: int,
        game_start_epoch_ms: int,
        max_drift_ms: int = 5000,
    ) -> CapturedFrame | None:
        """Align a Riot Match-v5 Timeline timestamp to the closest captured frame."""
        if not self._frames:
            return None
        target_epoch_ms = game_start_epoch_ms + target_game_ms
        nearest = min(self._frames, key=lambda f: abs(f.epoch_ms - target_epoch_ms))
        if abs(nearest.epoch_ms - target_epoch_ms) > max_drift_ms:
            return None
        if not nearest.path.exists():
            return None
        return nearest

    def cleanup(self) -> int:
        """Delete all stored frames after review (auto-cleanup guarantee)."""
        removed = 0
        while self._frames:
            frame = self._frames.popleft()
            if frame.path.exists():
                frame.path.unlink(missing_ok=True)
                removed += 1
        # Also remove any stray frame_*.jpg files in storage_dir
        if self.storage_dir.exists():
            for stray in self.storage_dir.glob("frame_*.jpg"):
                stray.unlink(missing_ok=True)
                removed += 1
        return removed
