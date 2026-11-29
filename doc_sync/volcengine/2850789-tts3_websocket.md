# 双向流式语音合成（WebSocket）
通过同一条 WebSocket 持续发送增量文本并接收音频，支持批次提交和打断。
WSS `wss://voice.cn-beijing.volces.com/api/v3/text-to-speech/{voice_id}/streaming-input`

## 握手请求头

X-Api-Key `string`
填写在控制台获取的[API Key](https://console.volcengine.com/speech/new/setting/apikeys?projectName=default)。

X-Request-Id `string`
可选。客户端请求标识，使用随机 UUID，便于排查。

## 路径参数

voice_id `string`
账号有权使用的音色 ID。构造 URL 时将其编码为单个路径段。
注意
仅支持语音合成大模型 3.0 音色，不支持 2.0 和 1.0 音色。可用音色详见[音色列表](https://docs.volcengine.com/docs/doubao-voice/voice-list-3-0-1)。

## 客户端事件

init `event`
连接建立后首先发送 `init` 事件配置合成参数，随后通过 `text` 事件的 `content` 字段发送待合成文本。

event `string`
固定为 `init`。



session_id `string`
可选，默认不设置。段落或多轮对话标识，用于关联同一上下文中的多次串行语音合成请求。建议为一段对话生成唯一 UUID，并在该对话的各次请求中传入相同值。独立对话使用不同值。服务端保留的历史上下文受轮数和超时时间限制。



model_id `string`
默认 `doubao-seed-tts-3.0`。模型须与音色及账号开通能力匹配。



language_code `string`
默认 `auto`。可选语种和方言代码见[语种列表](https://docs.volcengine.com/docs/doubao-voice/seed-tts-3-0-language-support)。建议显式指定。传入方言代码可指定合成口音，例如 `zh-CN-x-sichuan` 表示四川话。



output_format `object`
音频输出格式、采样率和码率。

format `string`
默认 `mp3`，可选 `mp3`、`pcm`、`ogg_opus`。



sample_rate `integer`
- `mp3` 和 `pcm` 默认 `24000` Hz，可选 `8000`、`16000`、`22050`、`24000`、`32000`、`44100`、`48000` Hz。
- `ogg_opus` 固定为 `48000` Hz。
传入 `output_format` 时，建议显式填写采样率。



bit_rate `integer`
- `mp3` 和 `ogg_opus` 默认 `64000` bps，可选 `64000` 或 `160000` bps。`mp3` 采样率为 `8000` Hz 时，码率只能为 `64000` bps。
- `pcm` 省略此字段。





voice_settings `object`
默认 `null`。可通过此对象配置语音的表达效果。

speed `number`
默认 `1.0`，取值范围 `0.5–2.0`。控制语速倍率。



volume `number`
默认 `1.0`，取值范围 `0.5–2.0`。控制音量倍率。



pitch `integer`
默认 `0`，取值范围 `-12–12`。控制音高偏移。



instructions `string[]`
默认 `[]`。可传入表达指令数组，例如 `["温柔自然"]`。



similarity_boost `boolean`
声音相似度增强，默认值为`false`，开启后可增强合成音频与复刻时上传的参考音频之间的相似度，使合成语音更贴近原说话人的声音特征。
说明
- 仅复刻音色支持使用该参数。
- 对声音还原度有较高要求时，建议开启。



dialect_boost `boolean`
默认 `false`，可选 `true` 或 `false`。依据 `instructions[0]` 中的指令增强方言表现。





enable_subtitle `boolean`
默认 `false`。在 `init` 中设置为 `true`，服务端通过同一条连接上的 `alignment` 事件返回字词级字幕时间戳。支持范围见[语种列表](https://docs.volcengine.com/docs/doubao-voice/seed-tts-3-0-language-support)。



pronunciation_dictionary `object`
默认 `null`。通过 `tone` 配置发音规则，可指定词语的发音或在合成前替换文本。

tone `string[]`
每条规则用 `/` 分隔原词和修正内容。
- 发音修正使用 `原词/(拼音音节)`。每个音节分别放在括号中，例如 `北京/(bei3)(jing1)`。
- 文本转写使用 `原词/目标文本`。例如 `omg/oh my god` 会先将 `omg` 替换为 `oh my god`，再合成语音。





watermark `object`
默认不添加水印。可通过此对象配置水印。

aigc_watermark `boolean`
默认 `false`，可选 `true` 或 `false`。开启后在合成结尾增加音频节奏标识。



aigc_metadata `object`
可选。隐式水印配置。

enable `boolean`
默认 `false`，可选 `true`（启用隐式水印）或 `false`（关闭）。



content_producer `string`
合成服务提供者的名称或编码。



produce_id `string`
内容制作编号。



content_propagator `string`
内容传播服务提供者的名称或编码。



propagate_id `string`
内容传播编号。







text_normalization `boolean`
默认 `true`，可选 `true`（开启）或 `false`（关闭）。文本归一化用于处理数字、日期等内容。



enable_markdown_filter `boolean`
默认 `false`，可选 `true` 或 `false`。开启后解析输入文本中的 Markdown 格式。



text `event`
发送一段增量文本。

event `string`
固定为 `text`。



content `string`
非空文本，字段名为 `content`。支持在文本中直接嵌入[音频情感标签（Inline Tag）](https://docs.volcengine.com/docs/doubao-voice/audio-emotion-tag-inline-best-practices)。



flush `event`
可选。需要分批合成并继续在同一会话发送文本时，用此事件提交当前批次。

event `string`
固定为 `flush`。



interrupt `event`
打断正在合成的音频。业务侧负责丢弃尚未播放的缓存；打断后的同会话可用事件仍待确认。

event `string`
固定为 `interrupt`。



close `event`
全部文本发送完毕后，发送一次 `close` 提交剩余文本并结束输入。继续接收服务端事件，直到收到结束原因为 `TTS_STREAM_FINAL_REASON_CLOSED` 的 `final`。

event `string`
固定为 `close`。



## 响应
握手成功时返回 `101 Switching Protocols`。此后服务端在 WebSocket 文本消息中返回 JSON，用顶层字段 `event` 区分事件类型。

### 服务端事件

ready `event`
会话已就绪。此时可以发送增量文本。

event `string`
固定为 `ready`。



session_id `string`
本次合成的会话标识。



audio `event`
返回一个音频片段。

event `string`
固定为 `audio`。



audio `string`
Base64 编码的音频片段。逐个解码后，按接收顺序拼接音频字节。



alignment `event`
当 `enable_subtitle` 为 `true` 且当前语种支持字幕时间戳时，服务端通过此事件返回一段文本及其字词级字幕时间戳。

event `string`
固定为 `alignment`。



text `string`
本段完整文本。



words `object[]`
字词对齐列表。每个元素描述一个字词及其在音频中的起止时间。

word `string`
该时间段对应的文本。



startTime `number`
起始时间，单位为秒。



endTime `number`
结束时间，单位为秒。





phonemes `array`
音素对齐列表，可为空数组。



final `event`
标记当前批次或会话结束。

event `string`
固定为 `final`。



is_final `boolean`
结束事件中为 `true`。



reason `string`
`TTS_STREAM_FINAL_REASON_FLUSHED` 表示服务端已返回通过 `flush` 提交的这批文本的全部音频片段。`TTS_STREAM_FINAL_REASON_CLOSED` 表示会话已结束。



error `event`
返回错误信息。详见[同步语音合成错误码](https://docs.volcengine.com/docs/doubao-voice/seed-tts-3-0-errors)。

event `string`
固定为 `error`。



error `object`
本次错误的类型、原因和排查标识。

type `string`
错误类别，例如 `validation_error`。



code `string`
错误码，供客户端判断如何处理。



message `string`
可读的错误信息。



param `string | null`
引发错误的字段路径，可能为空。



request_id `string`
请求标识，用于关联本次请求。





## 交互顺序
1. 初始化会话。建立连接并发送 `init`，等待服务端返回 `ready`。
2. 提交第一批文本。发送一条或多条 `text` 消息，再发送 `flush`。继续接收 `audio`，收到 `reason` 为 `TTS_STREAM_FINAL_REASON_FLUSHED` 的 `final` 时，本批音频已收齐。
3. 结束输入。在同一条连接上发送第二段 `text`，随后直接发送 `close`。
4. 接收剩余结果。继续接收音频和已启用的字幕时间戳，直到收到 `reason` 为 `TTS_STREAM_FINAL_REASON_CLOSED` 的 `final`。输出为 MP3 时，每批音频都有独立的文件头，应分别保存。

## 接收字幕时间戳
- 开启字幕时间戳时，在 `init` 中设置 `"enable_subtitle": true`，并选择支持该功能的[语种](https://docs.volcengine.com/docs/doubao-voice/seed-tts-3-0-language-support)。
- 接收字幕时间戳时，同一批次的 `alignment` 事件可能晚于 `reason` 为 `TTS_STREAM_FINAL_REASON_FLUSHED` 的 `final`。发送 `close` 后，继续接收音频和字幕时间戳，直到收到 `reason` 为 `TTS_STREAM_FINAL_REASON_CLOSED` 的 `final`。接收字幕时间戳时，同一批次的 `alignment` 事件可能晚于 `reason` 为 `TTS_STREAM_FINAL_REASON_FLUSHED` 的 `final`。发送 `close` 后，继续接收音频和字幕时间戳，直到收到 `reason` 为 `TTS_STREAM_FINAL_REASON_CLOSED` 的 `final`。

## API examples

### 不带字幕时间戳

#### JSONL

请求示例

```json
{"event": "init", "session_id": "<session_id>", "model_id": "doubao-seed-tts-3.0", "language_code": "zh", "output_format": {"format": "mp3", "sample_rate": 24000, "bit_rate": 64000}, "voice_settings": {"speed": 1.0, "volume": 1.0, "pitch": 0}, "text_normalization": true, "enable_subtitle": false}
{"event": "text", "content": "你好，欢迎来到今天的节目。"}
{"event": "flush"}
{"event": "text", "content": "接下来，我们一起听一段故事。"}
{"event": "close"}
```

响应示例

```json
{"event": "ready", "session_id": "<session_id>"}
{"event": "audio", "audio": "<base64_audio>"}
{"event": "final", "is_final": true, "reason": "TTS_STREAM_FINAL_REASON_FLUSHED"}
{"event": "audio", "audio": "<base64_audio>"}
{"event": "final", "is_final": true, "reason": "TTS_STREAM_FINAL_REASON_CLOSED"}
```

#### Python

请求示例

```python
# python -m pip install "websockets>=14,<16"
# 将 API Key 写入环境变量 VOLCENGINE_SPEECH_API_KEY，然后运行 python request.py。
# 每批音频保存为单独的 MP3 文件。
import asyncio
import base64
import json
import os
from pathlib import Path
from shutil import rmtree
from tempfile import mkdtemp
from uuid import uuid4

from websockets.asyncio.client import connect

VOICE_ID = "multi_female_tuanzi_v3_uranus_bigtts"
URL = f"wss://voice.cn-beijing.volces.com/api/v3/text-to-speech/{VOICE_ID}/streaming-input"


async def main():
    headers = {"X-Api-Key": os.environ["VOLCENGINE_SPEECH_API_KEY"]}
    async with connect(URL, additional_headers=headers) as ws:
        await ws.send(json.dumps({
            "event": "init",
            "session_id": str(uuid4()),
            "model_id": "doubao-seed-tts-3.0",
            "language_code": "zh",
            "enable_subtitle": False,
            "output_format": {"format": "mp3", "sample_rate": 24000, "bit_rate": 64000},
        }))
        ready = json.loads(await ws.recv())
        if ready["event"] != "ready":
            raise RuntimeError(ready)

        output_dir = Path(mkdtemp(prefix="speech-", dir="."))
        try:
            with (output_dir / "speech-1.mp3").open("wb") as audio:
                await ws.send(json.dumps({"event": "text", "content": "你好，欢迎来到今天的节目。"}, ensure_ascii=False))
                await ws.send('{"event": "flush"}')
                await receive_batch(ws, audio, "TTS_STREAM_FINAL_REASON_FLUSHED")

            with (output_dir / "speech-2.mp3").open("wb") as audio:
                await ws.send(json.dumps({"event": "text", "content": "接下来，我们一起听一段故事。"}, ensure_ascii=False))
                await ws.send('{"event": "close"}')
                await receive_batch(ws, audio, "TTS_STREAM_FINAL_REASON_CLOSED")
        except BaseException:
            rmtree(output_dir)
            raise
        print(f"音频已保存至 {output_dir}")


async def receive_batch(ws, audio, expected_reason):
    while True:
        frame = json.loads(await ws.recv())
        if frame["event"] == "audio":
            audio.write(base64.b64decode(frame["audio"], validate=True))
        elif frame["event"] == "error":
            raise RuntimeError(frame["error"])
        elif frame["event"] == "final" and frame["is_final"] is True:
            if frame["reason"] != expected_reason:
                raise RuntimeError(frame)
            if not audio.tell():
                raise RuntimeError("No audio received for this batch")
            return


if __name__ == "__main__":
    asyncio.run(asyncio.wait_for(main(), timeout=60))
```

响应示例

```json
{"event": "ready", "session_id": "<session_id>"}
{"event": "audio", "audio": "<base64_audio>"}
{"event": "final", "is_final": true, "reason": "TTS_STREAM_FINAL_REASON_FLUSHED"}
{"event": "audio", "audio": "<base64_audio>"}
{"event": "final", "is_final": true, "reason": "TTS_STREAM_FINAL_REASON_CLOSED"}
```

#### Go

请求示例

```go
// 单独复制此示例时，先在示例目录中执行以下命令安装依赖：
//
//	go mod init example.com/tts3
//	go get github.com/gorilla/websocket@v1.5.3
//
// 设置环境变量 VOLCENGINE_SPEECH_API_KEY，然后执行 go run request.go。
// 每批音频保存为单独的 MP3 文件。
package main

import (
	"context"
	"crypto/rand"
	"encoding/json"
	"fmt"
	"io"
	"log"
	"net/http"
	"os"
	"path/filepath"
	"time"

	"github.com/gorilla/websocket"
)

const (
	voiceID  = "multi_female_tuanzi_v3_uranus_bigtts"
	endpoint = "wss://voice.cn-beijing.volces.com/api/v3/text-to-speech/" + voiceID + "/streaming-input"
)

type streamEvent struct {
	Event   string          `json:"event"`
	Audio   []byte          `json:"audio"`
	IsFinal bool            `json:"is_final"`
	Reason  string          `json:"reason"`
	Error   json.RawMessage `json:"error"`
}

func main() {
	apiKey := os.Getenv("VOLCENGINE_SPEECH_API_KEY")
	if apiKey == "" {
		log.Fatal("set VOLCENGINE_SPEECH_API_KEY to your API key")
	}
	if err := synthesize(endpoint, apiKey); err != nil {
		log.Fatal(err)
	}
}

func synthesize(endpoint, apiKey string) (err error) {
	ctx, cancel := context.WithTimeout(context.Background(), time.Minute)
	defer cancel()
	headers := http.Header{"X-Api-Key": {apiKey}}
	ws, response, err := websocket.DefaultDialer.DialContext(ctx, endpoint, headers)
	if err != nil {
		if response != nil {
			defer response.Body.Close()
			return fmt.Errorf("WebSocket handshake HTTP %s: %w", response.Status, err)
		}
		return err
	}
	defer ws.Close()
	deadline, _ := ctx.Deadline()
	if err := ws.SetReadDeadline(deadline); err != nil {
		return err
	}
	if err := ws.SetWriteDeadline(deadline); err != nil {
		return err
	}

	sessionID, err := newSessionID()
	if err != nil {
		return err
	}
	if err := ws.WriteJSON(map[string]any{
		"event":           "init",
		"session_id":      sessionID,
		"model_id":        "doubao-seed-tts-3.0",
		"language_code":   "zh",
		"enable_subtitle": false,
		"output_format":   map[string]any{"format": "mp3", "sample_rate": 24000, "bit_rate": 64000},
	}); err != nil {
		return err
	}

	var ready streamEvent
	if err := ws.ReadJSON(&ready); err != nil {
		return fmt.Errorf("read ready event: %w", err)
	}
	if ready.Event != "ready" {
		return fmt.Errorf("expected ready, got %q (%s)", ready.Event, ready.Error)
	}

	outputDir, err := os.MkdirTemp(".", "speech-")
	if err != nil {
		return err
	}
	defer func() {
		if err != nil {
			os.RemoveAll(outputDir)
		}
	}()

	batches := []struct {
		text, action, reason string
	}{
		{"你好，欢迎来到今天的节目。", "flush", "TTS_STREAM_FINAL_REASON_FLUSHED"},
		{"接下来，我们一起听一段故事。", "close", "TTS_STREAM_FINAL_REASON_CLOSED"},
	}
	for index, batch := range batches {
		if err := ws.WriteJSON(map[string]string{"event": "text", "content": batch.text}); err != nil {
			return err
		}
		if err := ws.WriteJSON(map[string]string{"event": batch.action}); err != nil {
			return err
		}
		path := filepath.Join(outputDir, fmt.Sprintf("speech-%d.mp3", index+1))
		audio, err := os.Create(path)
		if err != nil {
			return err
		}
		receiveErr := receiveBatch(ws, audio, batch.reason)
		closeErr := audio.Close()
		if receiveErr != nil {
			return receiveErr
		}
		if closeErr != nil {
			return closeErr
		}
	}
	fmt.Printf("音频已保存至 %s\n", outputDir)
	return nil
}

func receiveBatch(ws *websocket.Conn, audio io.Writer, expectedReason string) error {
	written := 0
	for {
		var frame streamEvent
		if err := ws.ReadJSON(&frame); err != nil {
			return fmt.Errorf("read synthesis event: %w", err)
		}
		switch frame.Event {
		case "audio":
			size, err := audio.Write(frame.Audio)
			if err != nil {
				return err
			}
			written += size
		case "error":
			return fmt.Errorf("synthesis failed: %s", frame.Error)
		case "final":
			if !frame.IsFinal || frame.Reason != expectedReason || written == 0 {
				return fmt.Errorf("incomplete batch: final=%t, reason=%q, bytes=%d", frame.IsFinal, frame.Reason, written)
			}
			return nil
		}
	}
}

func newSessionID() (string, error) {
	var id [16]byte
	if _, err := rand.Read(id[:]); err != nil {
		return "", err
	}
	id[6] = (id[6] & 0x0f) | 0x40
	id[8] = (id[8] & 0x3f) | 0x80
	return fmt.Sprintf("%x-%x-%x-%x-%x", id[:4], id[4:6], id[6:8], id[8:10], id[10:]), nil
}
```

响应示例

```json
{"event": "ready", "session_id": "<session_id>"}
{"event": "audio", "audio": "<base64_audio>"}
{"event": "final", "is_final": true, "reason": "TTS_STREAM_FINAL_REASON_FLUSHED"}
{"event": "audio", "audio": "<base64_audio>"}
{"event": "final", "is_final": true, "reason": "TTS_STREAM_FINAL_REASON_CLOSED"}
```

### 带字幕时间戳

#### JSONL

请求示例

```json
{"event": "init", "session_id": "<session_id>", "model_id": "doubao-seed-tts-3.0", "language_code": "zh", "output_format": {"format": "mp3", "sample_rate": 24000, "bit_rate": 64000}, "voice_settings": {"speed": 1.0, "volume": 1.0, "pitch": 0}, "text_normalization": true, "enable_subtitle": true}
{"event": "text", "content": "欢迎来到城市博物馆。请沿这条路走到主展厅。"}
{"event": "close"}
```

响应示例

```json
{"event": "ready", "session_id": "<session_id>"}
{"event": "audio", "audio": "<base64_audio>"}
{"event": "alignment", "text": "欢迎来到城市博物馆。", "words": [{"word": "欢", "startTime": 0.045, "endTime": 0.235}, {"word": "迎", "startTime": 0.235, "endTime": 0.325}, {"word": "来", "startTime": 0.325, "endTime": 0.435}, {"word": "到", "startTime": 0.435, "endTime": 0.535}, {"word": "城", "startTime": 0.535, "endTime": 0.715}, {"word": "市", "startTime": 0.715, "endTime": 0.865}, {"startTime": 0.865, "endTime": 1.045, "word": "博"}, {"endTime": 1.125, "word": "物", "startTime": 1.045}, {"endTime": 1.365, "word": "馆。", "startTime": 1.125}], "phonemes": []}
{"event": "alignment", "text": "请沿这条路走到主展厅。", "words": [{"word": "请", "startTime": 1.84, "endTime": 1.915}, {"word": "沿", "startTime": 1.915, "endTime": 1.955}, {"word": "这", "startTime": 1.955, "endTime": 2.075}, {"word": "条", "startTime": 2.075, "endTime": 2.265}, {"word": "路", "startTime": 2.265, "endTime": 2.475}, {"word": "走", "startTime": 2.475, "endTime": 2.595}, {"word": "到", "startTime": 2.595, "endTime": 2.715}, {"word": "主", "startTime": 2.715, "endTime": 2.875}, {"word": "展", "startTime": 2.875, "endTime": 3.065}, {"endTime": 3.335, "word": "厅。", "startTime": 3.065}], "phonemes": []}
{"event": "final", "is_final": true, "reason": "TTS_STREAM_FINAL_REASON_CLOSED"}
```

#### Python

请求示例

```python
# python -m pip install "websockets>=14,<16"
# 将 API Key 写入环境变量 VOLCENGINE_SPEECH_API_KEY，然后运行 python with-timestamps.py。
import asyncio
import base64
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from websockets.asyncio.client import connect

VOICE_ID = "multi_female_tuanzi_v3_uranus_bigtts"
URL = f"wss://voice.cn-beijing.volces.com/api/v3/text-to-speech/{VOICE_ID}/streaming-input"


async def main():
    headers = {"X-Api-Key": os.environ["VOLCENGINE_SPEECH_API_KEY"]}
    async with connect(URL, additional_headers=headers) as ws:
        await ws.send(json.dumps({
            "event": "init",
            "session_id": str(uuid4()),
            "model_id": "doubao-seed-tts-3.0",
            "language_code": "zh",
            "enable_subtitle": True,
            "output_format": {"format": "mp3", "sample_rate": 24000, "bit_rate": 64000},
        }))
        ready = json.loads(await ws.recv())
        if ready["event"] != "ready":
            raise RuntimeError(ready)

        with TemporaryDirectory(dir=".") as tmp:
            partial = Path(tmp) / "speech.mp3"
            with partial.open("wb") as audio:
                await ws.send(json.dumps({"event": "text", "content": "欢迎来到城市博物馆。请沿这条路走到主展厅。"}, ensure_ascii=False))
                await ws.send('{"event": "close"}')
                await receive_audio(ws, audio)
            partial.replace("speech.mp3")


async def receive_audio(ws, audio):
    while True:
        frame = json.loads(await ws.recv())
        if frame["event"] == "audio":
            audio.write(base64.b64decode(frame["audio"], validate=True))
        elif frame["event"] == "alignment":
            print(frame["text"])
            for word in frame["words"]:
                print(f"  {word['startTime']:.3f}–{word['endTime']:.3f} s  {word['word']}")
        elif frame["event"] == "error":
            raise RuntimeError(frame["error"])
        elif frame["event"] == "final" and frame["is_final"] is True:
            if frame["reason"] != "TTS_STREAM_FINAL_REASON_CLOSED":
                raise RuntimeError(frame)
            if not audio.tell():
                raise RuntimeError("No audio received")
            return


if __name__ == "__main__":
    asyncio.run(asyncio.wait_for(main(), timeout=60))
```

响应示例

```json
{"event": "ready", "session_id": "<session_id>"}
{"event": "audio", "audio": "<base64_audio>"}
{"event": "alignment", "text": "欢迎来到城市博物馆。", "words": [{"word": "欢", "startTime": 0.045, "endTime": 0.235}, {"word": "迎", "startTime": 0.235, "endTime": 0.325}, {"word": "来", "startTime": 0.325, "endTime": 0.435}, {"word": "到", "startTime": 0.435, "endTime": 0.535}, {"word": "城", "startTime": 0.535, "endTime": 0.715}, {"word": "市", "startTime": 0.715, "endTime": 0.865}, {"startTime": 0.865, "endTime": 1.045, "word": "博"}, {"endTime": 1.125, "word": "物", "startTime": 1.045}, {"endTime": 1.365, "word": "馆。", "startTime": 1.125}], "phonemes": []}
{"event": "alignment", "text": "请沿这条路走到主展厅。", "words": [{"word": "请", "startTime": 1.84, "endTime": 1.915}, {"word": "沿", "startTime": 1.915, "endTime": 1.955}, {"word": "这", "startTime": 1.955, "endTime": 2.075}, {"word": "条", "startTime": 2.075, "endTime": 2.265}, {"word": "路", "startTime": 2.265, "endTime": 2.475}, {"word": "走", "startTime": 2.475, "endTime": 2.595}, {"word": "到", "startTime": 2.595, "endTime": 2.715}, {"word": "主", "startTime": 2.715, "endTime": 2.875}, {"word": "展", "startTime": 2.875, "endTime": 3.065}, {"endTime": 3.335, "word": "厅。", "startTime": 3.065}], "phonemes": []}
{"event": "final", "is_final": true, "reason": "TTS_STREAM_FINAL_REASON_CLOSED"}
```

#### Go

请求示例

```go
// 单独复制此示例时，先在示例目录中执行以下命令安装依赖：
//
//	go mod init example.com/tts3
//	go get github.com/gorilla/websocket@v1.5.3
//
// 设置环境变量 VOLCENGINE_SPEECH_API_KEY，然后执行 go run with-timestamps.go。
package main

import (
	"context"
	"crypto/rand"
	"encoding/json"
	"fmt"
	"io"
	"log"
	"net/http"
	"os"
	"time"

	"github.com/gorilla/websocket"
)

const (
	voiceID  = "multi_female_tuanzi_v3_uranus_bigtts"
	endpoint = "wss://voice.cn-beijing.volces.com/api/v3/text-to-speech/" + voiceID + "/streaming-input"
)

type streamEvent struct {
	Event   string          `json:"event"`
	Audio   []byte          `json:"audio"`
	Text    string          `json:"text"`
	Words   []wordTiming    `json:"words"`
	IsFinal bool            `json:"is_final"`
	Reason  string          `json:"reason"`
	Error   json.RawMessage `json:"error"`
}

type wordTiming struct {
	Word  string  `json:"word"`
	Start float64 `json:"startTime"`
	End   float64 `json:"endTime"`
}

func main() {
	apiKey := os.Getenv("VOLCENGINE_SPEECH_API_KEY")
	if apiKey == "" {
		log.Fatal("set VOLCENGINE_SPEECH_API_KEY to your API key")
	}
	if err := synthesize(endpoint, apiKey); err != nil {
		log.Fatal(err)
	}
}

func synthesize(endpoint, apiKey string) error {
	ctx, cancel := context.WithTimeout(context.Background(), time.Minute)
	defer cancel()
	headers := http.Header{"X-Api-Key": {apiKey}}
	ws, response, err := websocket.DefaultDialer.DialContext(ctx, endpoint, headers)
	if err != nil {
		if response != nil {
			defer response.Body.Close()
			return fmt.Errorf("WebSocket handshake HTTP %s: %w", response.Status, err)
		}
		return err
	}
	defer ws.Close()
	deadline, _ := ctx.Deadline()
	if err := ws.SetReadDeadline(deadline); err != nil {
		return err
	}
	if err := ws.SetWriteDeadline(deadline); err != nil {
		return err
	}

	sessionID, err := newSessionID()
	if err != nil {
		return err
	}
	if err := ws.WriteJSON(map[string]any{
		"event":           "init",
		"session_id":      sessionID,
		"model_id":        "doubao-seed-tts-3.0",
		"language_code":   "zh",
		"enable_subtitle": true,
		"output_format":   map[string]any{"format": "mp3", "sample_rate": 24000, "bit_rate": 64000},
	}); err != nil {
		return err
	}

	var ready streamEvent
	if err := ws.ReadJSON(&ready); err != nil {
		return fmt.Errorf("read ready event: %w", err)
	}
	if ready.Event != "ready" {
		return fmt.Errorf("expected ready, got %q (%s)", ready.Event, ready.Error)
	}

	audio, err := os.CreateTemp(".", ".speech-*.mp3")
	if err != nil {
		return err
	}
	defer os.Remove(audio.Name())
	defer audio.Close()

	if err := ws.WriteJSON(map[string]string{"event": "text", "content": "欢迎来到城市博物馆。请沿这条路走到主展厅。"}); err != nil {
		return err
	}
	if err := ws.WriteJSON(map[string]string{"event": "close"}); err != nil {
		return err
	}
	if err := receiveAudio(ws, audio); err != nil {
		return err
	}
	if err := audio.Close(); err != nil {
		return err
	}
	return os.Rename(audio.Name(), "speech.mp3")
}

func receiveAudio(ws *websocket.Conn, audio io.Writer) error {
	written := 0
	for {
		var frame streamEvent
		if err := ws.ReadJSON(&frame); err != nil {
			return fmt.Errorf("read synthesis event: %w", err)
		}
		switch frame.Event {
		case "audio":
			size, err := audio.Write(frame.Audio)
			if err != nil {
				return err
			}
			written += size
		case "alignment":
			fmt.Println(frame.Text)
			for _, word := range frame.Words {
				fmt.Printf("  %.3f–%.3f s  %s\n", word.Start, word.End, word.Word)
			}
		case "error":
			return fmt.Errorf("synthesis failed: %s", frame.Error)
		case "final":
			if !frame.IsFinal || frame.Reason != "TTS_STREAM_FINAL_REASON_CLOSED" || written == 0 {
				return fmt.Errorf("incomplete audio stream: final=%t, reason=%q, bytes=%d", frame.IsFinal, frame.Reason, written)
			}
			return nil
		}
	}
}

func newSessionID() (string, error) {
	var id [16]byte
	if _, err := rand.Read(id[:]); err != nil {
		return "", err
	}
	id[6] = (id[6] & 0x0f) | 0x40
	id[8] = (id[8] & 0x3f) | 0x80
	return fmt.Sprintf("%x-%x-%x-%x-%x", id[:4], id[4:6], id[6:8], id[8:10], id[10:]), nil
}
```

响应示例

```json
{"event": "ready", "session_id": "<session_id>"}
{"event": "audio", "audio": "<base64_audio>"}
{"event": "alignment", "text": "欢迎来到城市博物馆。", "words": [{"word": "欢", "startTime": 0.045, "endTime": 0.235}, {"word": "迎", "startTime": 0.235, "endTime": 0.325}, {"word": "来", "startTime": 0.325, "endTime": 0.435}, {"word": "到", "startTime": 0.435, "endTime": 0.535}, {"word": "城", "startTime": 0.535, "endTime": 0.715}, {"word": "市", "startTime": 0.715, "endTime": 0.865}, {"startTime": 0.865, "endTime": 1.045, "word": "博"}, {"endTime": 1.125, "word": "物", "startTime": 1.045}, {"endTime": 1.365, "word": "馆。", "startTime": 1.125}], "phonemes": []}
{"event": "alignment", "text": "请沿这条路走到主展厅。", "words": [{"word": "请", "startTime": 1.84, "endTime": 1.915}, {"word": "沿", "startTime": 1.915, "endTime": 1.955}, {"word": "这", "startTime": 1.955, "endTime": 2.075}, {"word": "条", "startTime": 2.075, "endTime": 2.265}, {"word": "路", "startTime": 2.265, "endTime": 2.475}, {"word": "走", "startTime": 2.475, "endTime": 2.595}, {"word": "到", "startTime": 2.595, "endTime": 2.715}, {"word": "主", "startTime": 2.715, "endTime": 2.875}, {"word": "展", "startTime": 2.875, "endTime": 3.065}, {"endTime": 3.335, "word": "厅。", "startTime": 3.065}], "phonemes": []}
{"event": "final", "is_final": true, "reason": "TTS_STREAM_FINAL_REASON_CLOSED"}
```
