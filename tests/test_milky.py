import importlib
import unittest
from tempfile import TemporaryDirectory

import httpx
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import nonebot
from nonebot.adapters.milky import Bot
from nonebot.adapters.milky.event import FriendMessageEvent, GroupMessageEvent

nonebot.init(driver="~aiohttp")
plugin = nonebot.load_plugin("nonebot-plugin-resolver")
assert plugin is not None
resolver = plugin.module
comments = importlib.import_module("nonebot-plugin-resolver.core.comment")


class MilkyTests(unittest.IsolatedAsyncioTestCase):
    async def test_file_routing(self):
        for cls, target in [(GroupMessageEvent, 111), (FriendMessageEvent, 222)]:
            event = Mock(spec=cls)
            event.data = SimpleNamespace(peer_id=111, sender_id=222)
            self.assertEqual(resolver.get_id_both(event), target)
            bot = Mock(spec=Bot, upload_group_file=AsyncMock(), upload_private_file=AsyncMock())
            await resolver.upload_both(bot, event, __file__, "a:b.txt")
            args = dict(raw=Path(__file__).read_bytes(), file_name="a_b.txt")
            if cls is GroupMessageEvent:
                bot.upload_group_file.assert_awaited_once_with(group_id=111, **args)
            else:
                bot.upload_private_file.assert_awaited_once_with(user_id=222, **args)

    async def test_forward(self):
        nodes = comments.format_bili_comments_to_nodes(
            "123", [dict(username="a", level=1, like=2, content="hello", image_bytes=[b"pic"])],
            "title", "bot"
        )
        bot = AsyncMock()
        await resolver.send_forward_both(bot, Mock(), nodes)
        data = bot.send.await_args.args[1].dump()["data"]["messages"]
        self.assertEqual(data[0]["user_id"], 123)
        self.assertEqual(data[1]["segments"][1]["data"]["uri"], "base64://cGlj")
        self.assertEqual(resolver.image("https://example.com/a").data["uri"], "https://example.com/a")

    async def test_direct_rejects_errors_and_uses_backup(self):
        bili = importlib.import_module("nonebot-plugin-resolver.core.bili23")
        good = b"\x00\x00\x00\x18ftypisom"
        calls = []

        def handle(request):
            calls.append(request.url.host)
            if len(calls) == 1:
                return httpx.Response(200, json={"success": True, "data": [
                    {"type": "info", "url": "https://www.bilibili.com/"},
                    *[{"type": "stream", "url": f"https://{host}/v.mp4"}
                      for host in ("localhost", "a.bilivideo.com", "b.bilivideo.com", "c.bilivideo.com")],
                ]})
            self.assertIn("bilibili.com", request.headers["referer"])
            if len(calls) == 2:
                return httpx.Response(403, content=b"denied")
            return httpx.Response(200, content=b"<html>error</html>" if len(calls) == 3 else good)

        with TemporaryDirectory() as directory:
            output = Path(directory) / "video.mp4"
            async with httpx.AsyncClient(transport=httpx.MockTransport(handle)) as client:
                await bili.download_direct(client, "BV1J5m2zKEqN", output)
            self.assertEqual(output.read_bytes(), good)
            self.assertEqual(calls[1:], ["a.bilivideo.com", "b.bilivideo.com", "c.bilivideo.com"])
