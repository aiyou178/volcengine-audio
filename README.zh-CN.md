# Volcengine Audio SDK

0.4.0 包含 TTS 3.0 协议模型和更新后的 Seeduplex 字段。

用于火山引擎（ByteDance）语音服务的 Python SDK，覆盖语音合成
（TTS）、语音识别（STT）和端到端实时语音对话能力。

[English README](README.md) | [维护说明](AGENTS.md)

## 功能特性

* **语音识别（STT）**：支持火山引擎 ASR V2 / V3 请求模型与协议辅助函数
* **语音合成（TTS）**：支持旧版协议及 TTS 3.0 HTTP JSONL/WebSocket JSON 模型
* **实时语音对话**：提供旧版二进制 S2S、Seeduplex 和 Seed Realtime JSON 模型
* **底层协议支持**：提供二进制协议头与事件工具函数
* **类型安全**：请求与响应模型基于 Pydantic 校验

## 文档

文档快照基线为 `2026-11-29`，Seed Realtime 核对日期为 `2026-12-11`。

本次同步覆盖 16 份官方文档，新增 TTS 3.0 HTTP 流式、WebSocket 流式、
音色、语种、错误码、模型兼容性和情感标签来源。原生 Seeduplex 新增
`extension.tts.extra.pronunciation_dict` 和 `post_process.pitch`；
接入指南也补充了人声与背景噪声要求。

TTS 3.0 使用 `voice.cn-beijing.volces.com`、`X-Api-Key` 鉴权和 JSON 事件，
与旧版二进制 **V3 API** 及其资源 ID 分开。功能变更和协议边界见
[版本记录](CHANGELOG.md)、[Seeduplex 字段覆盖](doc/seeduplex-schema-audit.md)
和 [TTS 3.0 字段覆盖](doc/tts3-schema-audit.md)。SDK 提供模型、校验编码和
事件解析；鉴权、传输、音频节奏和连接清理由调用方管理。

### 当前跟踪的上游文档

- 原生 Seeduplex API: `2026-11-12T04:45:23Z` - <https://www.volcengine.com/docs/6561/2549778?lang=zh>
- Seed Realtime API: `2026-12-04T09:09:49Z` - <https://docs.volcengine.com/docs/doubao-voice/seedrealtime>
- 原生 Seeduplex 接入必读: `2026-10-26T02:29:18Z` - <https://www.volcengine.com/docs/6561/2549732?lang=zh>
- 实时对话: `2026-09-28T06:55:02Z` - <https://www.volcengine.com/docs/6561/1594356?lang=zh>
- TTS WebSocket 双向流式 V3: `2026-05-25T08:51:30Z` - <https://www.volcengine.com/docs/6561/1329505?lang=zh>
- TTS WebSocket 单向流式 V3: `2026-05-25T08:49:18Z` - <https://www.volcengine.com/docs/6561/1719100?lang=zh>
- TTS HTTP Chunked/SSE V3: `2026-05-25T09:03:36Z` - <https://www.volcengine.com/docs/6561/1598757?lang=zh>
- STT 大模型流式识别: `2026-08-06T09:40:25Z` - <https://www.volcengine.com/docs/6561/1354869?lang=zh>
- TTS 1.x/2.x 音色列表: `2026-11-06T05:54:41Z` - <https://www.volcengine.com/docs/6561/1257544?lang=zh>
- TTS 3.0 概述: `2026-11-23T04:20:04Z` - <https://docs.volcengine.com/docs/doubao-voice/seed-tts-3-0-intro?lang=zh>
- TTS 3.0 HTTP 流式: `2026-11-27T07:45:43Z` - <https://docs.volcengine.com/docs/doubao-voice/seed-tts-3-0-http-streaming?lang=zh>
- TTS 3.0 WebSocket 流式: `2026-11-27T07:46:58Z` - <https://docs.volcengine.com/docs/doubao-voice/seed-tts-3-0-websocket?lang=zh>
- TTS 3.0 音色列表: `2026-11-27T02:42:00Z` - <https://docs.volcengine.com/docs/doubao-voice/voice-list-3-0-1?lang=zh>
- TTS 3.0 语种列表: `2026-11-23T04:11:29Z` - <https://docs.volcengine.com/docs/doubao-voice/seed-tts-3-0-language-support?lang=zh>
- TTS 3.0 错误码: `2026-11-24T03:43:41Z` - <https://docs.volcengine.com/docs/doubao-voice/seed-tts-3-0-errors?lang=zh>
- TTS 模型兼容性: `2026-11-23T12:35:32Z` - <https://docs.volcengine.com/docs/doubao-voice/model-list?lang=zh>
- TTS 情感标签: `2026-11-23T07:17:55Z` - <https://docs.volcengine.com/docs/doubao-voice/audio-emotion-tag-inline-best-practices?lang=zh>

## 安装

要求 Python 3.11 或更高版本，CI 覆盖 Python 3.11 至 3.15。
Python 3.15 及以上版本要求 orjson 3.12+ 和 Pydantic 2.14+。

### 从 PyPI 安装

```bash
pip install volcengine-audio
```

### 从源码安装

```bash
git clone https://github.com/aiyou178/volcengine-audio.git
cd volcengine-audio
pip install -e .
```

## 开发

```bash
# 从本仓库根目录运行
uv sync --extra dev
uv run pytest tests
uv run ruff check src tests
uv run ruff format src tests
```

该仓库作为独立 SDK 发布。代码放在 `src/volcengine_audio`，测试放在
`tests`。

## 快速开始

### Seed Realtime 1.0

使用 `SEED_REALTIME_URL`、`encode_seed_realtime_request` 和
`parse_seed_realtime_event`，会话模型指定 `1.3.0.0`。服务端通过
`response.created`、`response.canceled` 和 `response.done` 划分播报。
用量随 `event.response.usage` 返回。

### 原生 Seeduplex

```python
from volcengine_audio import SeeduplexEvent, encode_seeduplex_request

request_frame = encode_seeduplex_request({
    'type': 'session.create',
    'session': {
        'model': '1.2.6.1',
        'instructions': '请简短回答。',
        'audio': {
            'input': {'format': {'type': 'pcm', 'rate': 16000}},
            'output': {'format': {'type': 'pcm_s16le', 'rate': 24000}},
        },
        'tools': [],
    },
    'extension': {
        'tts': {'extra': {
            'pronunciation_dict': {'tone': ['北京/(bei3)(jing1)']},
            'post_process': {'pitch': 2},
        }},
    },
})

# 将 request_frame 作为 WebSocket 文本帧发送，随后解析服务端响应。
event = SeeduplexEvent.model_validate_json(
    '{"type":"session.created","session":{"id":"example-session"}}'
)
print(event.session.id)
```

编码器保留显式传入的字段，支持会话部分更新，以及通过 `tools: []` 清空工具。
输出格式中，`pcm_s16le` 为 16 位 PCM，`pcm` 为 32 位 PCM，`ogg_opus` 为
Ogg Opus；原生接口输出均为 24 kHz。
单声道 PCM16 输入按实时节奏发送 20 ms 分片（16 kHz 时每片 640 字节）；
暂停或恢复输入时发送原生静音或取消静音事件。
工具结果通过 `conversation.item.create` 回传，条目携带 `role: "tool"`、原始
`call_id` 和 `content: [{"type": "input_text", "text": completed_result}]`。
同批调用的全部结果应聚合后一次性回传。

### TTS 3.0

```python
from volcengine_audio import (
    encode_tts3_http_request,
    encode_tts3_request,
    parse_tts3_event,
    tts3_http_url,
    tts3_websocket_url,
)

voice_id = 'multi_female_tuanzi_v3_uranus_bigtts'
http_url = tts3_http_url(voice_id)
http_body = encode_tts3_http_request({
    'text': '[happy]你好，欢迎来到北京。',
    'language_code': 'zh',
    'enable_subtitle': True,
    'pronunciation_dictionary': {'tone': ['北京/(bei3)(jing1)']},
    'voice_settings': {'pitch': 2},
})

websocket_url = tts3_websocket_url(voice_id)
init_frame = encode_tts3_request({
    'event': 'init',
    'model_id': 'doubao-seed-tts-3.0',
    'enable_subtitle': True,
})
text_frame = encode_tts3_request({'event': 'text', 'content': '你好。'})
close_frame = encode_tts3_request({'event': 'close'})

event = parse_tts3_event('{"event":"audio","audio":"AAEC"}')
audio_bytes = event.audio_bytes
```

HTTP 和 WebSocket 请求头使用 `X-Api-Key`，HTTP 正文使用
`Content-Type: application/json`。WebSocket 收到 `ready` 后再发送文本。
HTTP 响应先拼接、拆分为完整 JSONL 行，再逐行解析。
`flush` 提交当前批次并保留会话；批次 `final` 后仍可能收到字幕。
持续接收音频与字幕，直到 `event.is_session_closed` 为真。这两个端点须使用
3.0 音色 ID。请求字段及协议边界见 [TTS 3.0 覆盖记录](doc/tts3-schema-audit.md)。

### 语音识别（STT）

```python
from volcengine_audio import (
    VolcengineAsrRequestV3,
    VolcengineAsrFunctionsV3,
    STTAudioFormatV3,
)

asr_request = VolcengineAsrRequestV3(
    audio=VolcengineAsrRequestV3.Audio(
        format=STTAudioFormatV3.wav,
        rate=16000,
    ),
    request=VolcengineAsrRequestV3.Request(
        model_name="bigmodel",
        enable_itn=True,
        enable_punc=True,
    ),
)

request_params = asr_request.model_dump(exclude_none=True)
full_request = VolcengineAsrFunctionsV3.generate_asr_full_client_request(
    sequence=1,
    request_params=request_params,
    compression=True,
)

audio_request = VolcengineAsrFunctionsV3.generate_asr_audio_only_request(
    sequence=2,
    audio=audio_chunk,
    compress=True,
)

response_data = VolcengineAsrFunctionsV3.parse_response(server_response)
print(response_data['message'])
```

### 语音合成（TTS）

```python
from volcengine_audio import (
    VolcengineTTSBidirectionRequest,
    VolcengineTTSFunctions,
    TTSBigmodelModelType,
    TTSAudioFormat,
    EventSend,
)

tts_request = VolcengineTTSBidirectionRequest(
    event=EventSend.StartSession,
    req_params=VolcengineTTSBidirectionRequest.ReqParams(
        text="Hello, this is a test.",
        speaker="zh_female_vv_jupiter_bigtts",
        model=TTSBigmodelModelType.seed_tts_1_1,
        audio_params=VolcengineTTSBidirectionRequest.ReqParams.AudioParams(
            format=TTSAudioFormat.mp3,
            sample_rate=24000,
        ),
    ),
)

connection_payload = VolcengineTTSFunctions.start_connection_payload()

session_payload = VolcengineTTSFunctions.start_session_payload(
    session_id="unique-session-id",
    req_params=tts_request.req_params.model_dump(exclude_none=True),
)

event, session_id, payload = VolcengineTTSFunctions.extract_response_payload(
    server_response
)
```

### 实时语音对话

```python
from volcengine_audio import (
    RealtimeDialogueConfig,
    RealtimeDialogueFunctions,
    ChatTTSTextRequest,
)

config = RealtimeDialogueConfig(
    dialog=RealtimeDialogueConfig.DialogConfig(
        bot_name="AI Assistant",
        system_role="You are a helpful assistant.",
        speaking_style="Professional and friendly.",
    ),
    tts=RealtimeDialogueConfig.TTSConfig(
        speaker=RealtimeDialogueConfig.TTSConfig.Speaker.zh_female_vv_jupiter_bigtts,
    ),
)

connection = RealtimeDialogueFunctions.start_connection_payload()

session = RealtimeDialogueFunctions.start_session_payload(
    session_id="session-123",
    config=config,
)

audio_payload = RealtimeDialogueFunctions.task_request_payload(
    session_id="session-123",
    audio_data=audio_bytes,
)

tts_payload = RealtimeDialogueFunctions.chat_tts_text_payload(
    session_id="session-123",
    tts_request=ChatTTSTextRequest(
        start=True,
        content="Hello!",
        end=True,
    ),
)

finish = RealtimeDialogueFunctions.finish_session_payload("session-123")
```

## 模块概览

* `volcengine_audio.protocol`：协议头、事件、序列化与压缩定义
* `volcengine_audio.stt`：STT 请求/响应模型和辅助函数
* `volcengine_audio.tts`：TTS 请求/响应模型和辅助函数
* `volcengine_audio.realtime`：实时语音对话配置、事件模型和辅助函数

更完整的符号清单和协议说明可参考英文版 [`README.md`](README.md)
中的 API Reference，或者直接查看 `src/volcengine_audio/` 源码。

## 许可证

MIT
