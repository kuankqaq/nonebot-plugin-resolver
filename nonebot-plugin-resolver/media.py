from nonebot.adapters.milky import MessageSegment


def image(source):
    if isinstance(source, bytes):
        return MessageSegment.image(raw=source)
    return MessageSegment.image(url=source)
