import asyncio
from pathlib import Path

import httpx
from nonebot import logger

from .constants import COMMON_HEADER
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

    process = await asyncio.create_subprocess_exec(
        "ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", str(path),
        "-map", "0:v:0", "-map", "0:a?", "-c", "copy", "-f", "null", "-",
    )
    try:
        status = await asyncio.wait_for(process.wait(), timeout=30)
    finally:
        if process.returncode is None:
            process.kill()
            await process.wait()
    if status:
        raise ValueError("Invalid MP4 streams")
    logger.info(f"X 视频校验完成，准备直接发送 {size / 1048576:.2f} MiB")
