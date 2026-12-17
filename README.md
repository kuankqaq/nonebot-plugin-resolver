<div align="center">
  <a href="https://v2.nonebot.dev/store"><img src="https://wp-cdn.4ce.cn/v2/CYivue4.png" width="240" height="240" alt="NoneBotPluginLogo"></a>
</div>

<div align="center">

[//]: # (# nonebot-plugin-resolver)

---

_✨ NoneBot2 链接分享解析器插件（nonebot-plugin-resolver） ✨_


<a href="./LICENSE">
    <img src="https://img.shields.io/github/license/owner/nonebot-plugin-resolver.svg" alt="license">
</a>
<a href="https://pypi.org/project/nonebot-plugin-resolver">
    <img src="https://img.shields.io/pypi/v/nonebot-plugin-resolver.svg" alt="pypi">
</a>
<img src="https://img.shields.io/badge/python-3.9+-blue.svg" alt="python">

</div>

## 📖 介绍

适用于NoneBot2的解析视频、图片链接/小程序插件，tiktok、bilibili、twitter等实时发送！
## 💿 安装

本分支使用 Milky 适配器。注册适配器并配置 MILKY_CLIENTS 后，在 NoneBot 所在环境安装并加载插件。

```sh
python -m pip install git+https://github.com/kuankqaq/nonebot-plugin-resolver.git
```

```python
nonebot.load_plugin("nonebot-plugin-resolver")
```

X 链接通过 FxTwitter 获取正文和媒体。首个视频全程叠加 50% 黑色遮罩，保留原声，封面从遮罩后的视频生成。正文、原文链接和视频放在同一条合并转发中。处理失败时不会回退发送原视频。

B 站首 P 会将公开 BV 号提交给 `vrcbilibili.xn--o8z.tw` 获取 MP4 直链。直链不可用或指定其他分 P 时使用 B 站原生接口。

本地媒体以 Base64 传给协议端，两个服务无需共享文件目录。视频合并需要 FFmpeg，抖音签名需要 Node.js。可选的 render 扩展提供评论图片渲染。

### 🛠️ 外部依赖变更
如需完整体验评论渲染，需确保环境安装了以下依赖（插件内已做 `ImportError` 捕获，未安装会安全降级到文字合并转发模式）：
- `nonebot_plugin_htmlrender`
- `pillow` (PIL)
- `aiohttp`
## ⚙️ 配置

在 nonebot2 项目的`.env`文件中添加下表中的可选配置

```
XHS_CK='' #xhs cookie
DOUYIN_CK='' # douyin's cookie, 格式：odin_tt=xxx;passport_fe_beating_status=xxx;sid_guard=xxx;uid_tt=xxx;uid_tt_ss=xxx;sid_tt=xxx;sessionid=xxx;sessionid_ss=xxx;sid_ucp_v1=xxx;ssid_ucp_v1=xxx;passport_assist_user=xxx;ttwid=xxx;
IS_OVERSEA=False # 是否是海外服务器部署
RESOLVER_PROXY = "http://127.0.0.1:7890" # 代理
R_GLOBAL_NICKNAME="" # 解析前缀名
BILI_SESSDATA='' # bilibili sessdata 填写后可附加: 总结等功能
VIDEO_DURATION_MAXIMUM=480 # 视频最大解析长度，默认480s为8分钟，计算公式为480s/60s=8mins
GLOBAL_RESOLVE_CONTROLLER="" # 全局禁止的解析，示例 GLOBAL_RESOLVE_CONTROLLER="bilibili,dy" 表示禁止了哔哩哔哩和抖，GLOBAL_RESOLVE_CONTROLLER=""说明都不禁止，（大部分是缩写）请严格遵守选项: bilibili,dy,tiktok,ac,twitter,xiaohongshu,youtube.netease,kugou,wb
```

## 🕹️ 开启 & 关闭解析

默认不获取或发送评论区。管理员可在当前群开启评论，设置在重启后保留。

```shell
@机器人 开启解析
@机器人 关闭解析
@机器人 开启评论
@机器人 关闭评论
@机器人 切换评论模式 #在 `【HTML图片渲染】` 和 `【文字合并转发】` 模式间切换
查看关闭解析
```

## 🤳🏿 在线观看如何获取 Cookie

> 由群友 `@麦满分` 提供

https://github.com/user-attachments/assets/7ead6d62-a36c-4e8d-bb5d-6666749dfb26

## youtube 解析可能存在的问题
- 网络问题, 自行解决
- 解析失败可能是因为人机检测，建议先自行使用 `yt-dlp` 测试，确定后将 youtube 的 cookies 以 **Netscape** 的格式导出为 `ytb_cookies.txt`，放到 nonebot 工作目录

## 🎉 使用 & 效果图
<img src="https://s2.loli.net/2024/08/12/l8ISa1Gv76OHuML.webp" width="50%" height="50%">
<img src="https://s2.loli.net/2024/08/12/Ojlh6Nr9SiRmvuB.webp" width="50%" height="50%">
<img src="https://s2.loli.net/2024/08/12/MF4xyhESYZBzcwL.webp" width="50%" height="50%">
<img src="https://s2.loli.net/2024/08/12/nDpB6Y9yHvmtKjU.webp" width="50%" height="50%">
<img src="https://s2.loli.net/2024/08/12/I5VWuASNFTmakw1.webp" width="50%" height="50%">

## 开发 && 发版

发版 Action:
```shell
git tag <tag_name>

git push origin --tags
```

## 贡献

同时感谢以下开发者对 `Nonebot - R插件` 作出的贡献：

<a href="https://github.com/zhiyu1998/nonebot-plugin-resolver/graphs/contributors">
  <img src="https://contrib.rocks/image?repo=zhiyu1998/nonebot-plugin-resolver&max=1000" />
</a>
