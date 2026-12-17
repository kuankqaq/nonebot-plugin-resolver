import asyncio
from pathlib import Path

import httpx
from nonebot import logger

from .constants import COMMON_HEADER, VIDEO_MAX_MB
from nonebot.adapters.milky import MessageSegment


def image(source):
    if isinstance(source, bytes):
        return MessageSegment.image(raw=source)
    return MessageSegment.image(url=source)


async def download_x_video(url: str, path: Path, proxy: str | None):
    async with httpx.AsyncClient(proxy=proxy, timeout=60, headers=COMMON_HEADER) as client:
        async with client.stream("GET", url, follow_redirects=True) as response:
            response.raise_for_status()
            expected = response.headers.get("content-length")
            size = 0
            with path.open("wb") as output:
                async for chunk in response.aiter_bytes(256 * 1024):
                    if not size and chunk[4:8] != b"ftyp":
                        raise ValueError("Invalid MP4 header")
                    size += output.write(chunk)
            if not size or (expected and size != int(expected)):
                raise ValueError("Incomplete MP4")


async def masked_video(url: str, directory: Path, proxy: str | None):
    source = directory / "source.mp4"
    output = directory / "masked.mp4"
    thumb = directory / "masked.jpg"
    await download_x_video(url, source, proxy)
    process = await asyncio.create_subprocess_exec(
        "ffmpeg", "-nostdin", "-v", "error", "-xerror", "-threads", "1", "-i", str(source),
        "-filter_complex",
        "[0:v:0]format=yuv420p,drawbox=x=0:y=0:w=iw:h=ih:color=black@0.5:t=fill,split=2[v][cover];"
        "[cover]scale=320:-2[preview]",
        "-map", "[v]", "-map", "0:a:0?", "-c:v", "libx264", "-preset", "veryfast",
        "-crf", "22", "-threads", "1", "-c:a", "copy", "-movflags", "+faststart", str(output),
        "-map", "[preview]", "-frames:v", "1", "-update", "1", str(thumb),
    )
    try:
        status = await asyncio.wait_for(process.wait(), timeout=900)
    finally:
        if process.returncode is None:
            process.kill()
            await process.wait()
    if status or not output.stat().st_size or not thumb.stat().st_size:
        raise ValueError("X video mask failed")
    if output.stat().st_size > VIDEO_MAX_MB * 1024 * 1024:
        raise ValueError("Masked video exceeds the Milky upload limit")
    logger.info(f"X 视频全程遮罩完成 {output.stat().st_size / 1048576:.2f} MiB")
    return MessageSegment.video(raw=await asyncio.to_thread(output.read_bytes), thumb_raw=thumb.read_bytes())
