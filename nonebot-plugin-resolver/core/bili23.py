import asyncio
from pathlib import Path

import aiofiles
import httpx
from nonebot import logger

from ..constants import BILIBILI_HEADER


PARSE_API = "https://vrcbilibili.xn--o8z.tw/api/parse/video/"


async def fetch_media(client, url, path, *, mp4=False):
    async with client.stream("GET", url, headers=BILIBILI_HEADER) as response:
        if response.status_code != 200:
            raise ValueError(f"HTTP {response.status_code}")
        size = 0
        async with aiofiles.open(path, "wb") as file:
            async for chunk in response.aiter_bytes(256 * 1024):
                if not size and chunk[4:8] not in ((b"ftyp",) if mp4 else (b"ftyp", b"styp", b"moof")):
                    raise ValueError("响应不是 MP4 媒体")
                size += len(chunk)
                await file.write(chunk)
        expected = response.headers.get("content-length")
        if not size or (expected and size != int(expected)):
            raise ValueError("媒体文件不完整")
        logger.info(f"B站下载完成 {size / 1048576:.2f} MiB")


async def download_direct(client, bvid, output):
    response = await client.get(PARSE_API + bvid)
    response.raise_for_status()
    payload = response.json()
    if not isinstance(payload, dict) or payload.get("success") is not True or not isinstance(payload.get("data"), list):
        raise ValueError("解析接口未返回可用数据")
    for item in payload["data"]:
        if not isinstance(item, dict) or item.get("type") != "stream":
            continue
        url = item.get("url")
        if not isinstance(url, str):
            continue
        try:
            target = httpx.URL(url)
            if target.scheme != "https" or not target.host.endswith(".bilivideo.com") or target.port is not None:
                continue
            await fetch_media(client, target, output, mp4=True)
            return
        except (httpx.HTTPError, httpx.InvalidURL, ValueError) as exc:
            reason = str(exc) if isinstance(exc, ValueError) else type(exc).__name__
            logger.warning(f"B站直链下载失败：{reason}")
    raise ValueError("无可用 MP4 线路")


async def download_bili(video, bvid, page, directory):
    output = Path(directory) / f"{bvid}.mp4"
    async with httpx.AsyncClient(timeout=httpx.Timeout(30, connect=10)) as client:
        # The BV-only endpoint cannot reliably select later parts.
        if page == 0:
            try:
                await download_direct(client, bvid, output)
                return str(output)
            except (httpx.HTTPError, ValueError) as exc:
                logger.warning(f"B站直链不可用，尝试原生接口：{type(exc).__name__}")

        data = await video.get_download_url(page_index=page)
        if not data.get("dash"):
            links = data.get("durl") or []
            if len(links) != 1:
                raise ValueError("未找到单文件视频")
            await fetch_media(client, links[0]["url"], output, mp4=True)
            return str(output)

        from bilibili_api.video import VideoDownloadURLDataDetecter
        try:
            video_stream, audio_stream = VideoDownloadURLDataDetecter(data).detect_best_streams()[:2]
            urls = [video_stream.url, audio_stream.url]
        except (ValueError, IndexError, KeyError, AttributeError, TypeError):
            tracks = [data["dash"][kind][0] for kind in ("video", "audio")]
            urls = [track.get("baseUrl") or track["base_url"] for track in tracks]
        paths = [Path(directory) / f"{kind}.m4s" for kind in ("video", "audio")]
        results = await asyncio.gather(
            *(fetch_media(client, url, path) for url, path in zip(urls, paths)),
            return_exceptions=True,
        )
        for result in results:
            if isinstance(result, BaseException):
                raise result
        process = await asyncio.create_subprocess_exec(
            "ffmpeg", "-v", "error", "-y", "-i", str(paths[0]), "-i", str(paths[1]),
            "-c", "copy", str(output),
        )
        if await process.wait() or not output.is_file() or not output.stat().st_size:
            raise ValueError("音视频合并失败")
        return str(output)


def extra_bili_info(video_info):
    """
        格式化视频信息
    """
    video_state = video_info['stat']
    video_like, video_coin, video_favorite, video_share, video_view, video_danmaku, video_reply = video_state['like'], \
        video_state['coin'], video_state['favorite'], video_state['share'], video_state['view'], video_state['danmaku'], \
        video_state['reply']

    video_data_map = {
        "点赞": video_like,
        "硬币": video_coin,
        "收藏": video_favorite,
        "分享": video_share,
        "总播放量": video_view,
        "弹幕数量": video_danmaku,
        "评论": video_reply
    }

    video_info_result = ""
    for key, value in video_data_map.items():
        if int(value) > 10000:
            formatted_value = f"{value / 10000:.1f}万"
        else:
            formatted_value = value
        video_info_result += f"{key}: {formatted_value} | "

    return video_info_result
