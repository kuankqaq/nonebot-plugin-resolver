import importlib
import unittest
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
