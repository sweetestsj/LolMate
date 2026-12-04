"""Unit tests for M2 1 FPS 720p ring buffer, alignment, minimap cropper, and frame endpoints."""

from io import BytesIO
from pathlib import Path

from fastapi.testclient import TestClient
from PIL import Image

from lolmate.capture import FrameRingBuffer, crop_minimap, render_synthetic_frame
from lolmate.main import create_app


def test_ring_buffer_bounds_eviction_and_cleanup(tmp_path: Path) -> None:
    sample_jpeg = render_synthetic_frame("Dragon Setup", "13:35", x=9680, y=4620, symbol="??")
    buf = FrameRingBuffer(
        storage_dir=tmp_path / "frames", max_frames=3, grab_fn=lambda: sample_jpeg
    )

    for sec in range(5):
        buf.capture_once(epoch_ms=1_000_000 + sec * 1000)

    assert len(buf) == 3
    remaining_files = list((tmp_path / "frames").glob("frame_*.jpg"))
    assert len(remaining_files) == 3
    # Oldest two evicted
    assert not (tmp_path / "frames" / "frame_1000000.jpg").exists()
    assert not (tmp_path / "frames" / "frame_1001000.jpg").exists()
    assert (tmp_path / "frames" / "frame_1004000.jpg").exists()

    removed = buf.cleanup()
    assert removed == 3
    assert len(buf) == 0
    assert list((tmp_path / "frames").glob("frame_*.jpg")) == []


def test_ring_buffer_timestamp_alignment(tmp_path: Path) -> None:
    jpeg = render_synthetic_frame("Skirmish", "05:42", symbol="✓")
    buf = FrameRingBuffer(storage_dir=tmp_path / "align", max_frames=10)
    game_start = 1_700_000_000_000

    buf.push_frame(game_start + 10_000, jpeg)
    buf.push_frame(game_start + 11_000, jpeg)
    buf.push_frame(game_start + 12_000, jpeg)

    hit = buf.find_nearest_frame(target_game_ms=11_300, game_start_epoch_ms=game_start)
    assert hit is not None
    assert hit.epoch_ms == game_start + 11_000

    miss = buf.find_nearest_frame(
        target_game_ms=50_000,
        game_start_epoch_ms=game_start,
        max_drift_ms=3000,
    )
    assert miss is None


def test_minimap_crop_right_and_left_sides() -> None:
    right_frame = render_synthetic_frame("Test", "10:00", minimap_side="right")
    left_frame = render_synthetic_frame("Test", "10:00", minimap_side="left")

    with Image.open(BytesIO(right_frame)) as full:
        assert full.size == (1280, 720)

    mm_right = crop_minimap(right_frame, side="right", zoom_size=320)
    mm_left = crop_minimap(left_frame, side="left", zoom_size=320)

    with Image.open(BytesIO(mm_right)) as img_r, Image.open(BytesIO(mm_left)) as img_l:
        assert img_r.size == (320, 320)
        assert img_l.size == (320, 320)


def test_demo_frame_and_minimap_http_endpoints() -> None:
    client = TestClient(create_app())
    review = client.get("/api/demo/review?lang=en&minimap_side=left").json()
    first = review["moments"][0]
    assert first["frame_url"].endswith("minimap_side=left")
    assert first["minimap_url"].endswith("minimap_side=left")

    res_frame = client.get(first["frame_url"])
    assert res_frame.status_code == 200
    assert res_frame.headers["content-type"] == "image/jpeg"
    with Image.open(BytesIO(res_frame.content)) as img:
        assert img.size == (1280, 720)

    res_mm = client.get(first["minimap_url"])
    assert res_mm.status_code == 200
    assert res_mm.headers["content-type"] == "image/jpeg"
    with Image.open(BytesIO(res_mm.content)) as img:
        assert img.size == (320, 320)

    assert client.get("/api/demo/frames/does_not_exist.jpg").status_code == 404
