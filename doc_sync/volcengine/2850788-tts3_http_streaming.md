# 单向流式语音合成（HTTP）
一次性提交完整文本，服务端通过 HTTP 流式返回 JSONL 事件，包含音频和可选的字幕时间戳。客户端可边接收边解码音频片段。
POST `https://voice.cn-beijing.volces.com/api/v3/text-to-speech/{voice_id}/streaming`

## 请求头

X-Api-Key `string`
填写在控制台获取的[API Key](https://console.volcengine.com/speech/new/setting/apikeys?projectName=default)。

Content-Type `string`
`application/json`。

X-Request-Id `string`
可选。客户端请求标识，使用随机 UUID，便于排查。

## 路径参数

voice_id `string`
账号有权使用的音色 ID。构造 URL 时将其编码为单个路径段。
注意
仅支持语音合成大模型 3.0 音色，不支持 2.0 和 1.0 音色。可用音色详见[音色列表](https://docs.volcengine.com/docs/doubao-voice/voice-list-3-0-1)。

## 请求体

text `string`
普通文本输入时必选，最长 `10000` 字符。与 `ssml` 二选一，不能同时提交。支持在文本中直接嵌入[音频情感标签（Inline Tag）](https://docs.volcengine.com/docs/doubao-voice/audio-emotion-tag-inline-best-practices)。

ssml `string`
可选。完整 SSML 文本，与 `text` 互斥；支持的标签范围须在目标版本确认。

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
默认 `false`。设置为 `true` 后，服务端通过 `alignment` 事件返回字词级字幕时间戳。支持范围见[语种列表](https://docs.volcengine.com/docs/doubao-voice/seed-tts-3-0-language-support)。

pronunciation_dictionary `object`
默认 `null`。通过 `tone` 配置发音规则，可指定词语的发音或在合成前替换文本。

tone `string[]`
每条规则用 `/` 分隔原词和修正内容。
- 发音修正使用 `原词/(拼音音节)`。每个音节分别放在括号中，例如 `北京/(bei3)(jing1)`。
- 文本转写使用 `原词/目标文本`。例如 `omg/oh my god` 会先将 `omg` 替换为 `oh my god`，再合成语音。



session_id `string`
可选，默认不设置。段落或多轮对话标识，用于关联同一上下文中的多次串行语音合成请求。建议为一段对话生成唯一 UUID，并在该对话的各次请求中传入相同值。独立对话使用不同值。服务端保留的历史上下文受轮数和超时时间限制。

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

silence_duration `number`
默认 `0` ms，取值范围 `0–30000` ms。静音仅追加在整段文本的最后一句末尾。

## 响应
- 响应格式为 JSONL。成功时返回 `200 OK`，`Content-Type` 为 `text/plain; charset=utf-8`。
- 读取事件时，按换行符拆分 JSONL，每行通过顶层 `event` 字段标识事件类型。一个 HTTP 数据块可能包含半行或多行。
- 音频和结束信号按事件处理。收到 `ready` 后，逐段解码并拼接 `audio` 事件中的音频。收到 `reason` 为 `TTS_STREAM_FINAL_REASON_CLOSED` 的 `final` 事件时结束接收。

ready `event`
会话已就绪。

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
标记合成结束。

event `string`
固定为 `final`。



is_final `boolean`
结束事件中为 `true`。



reason `string`
`TTS_STREAM_FINAL_REASON_CLOSED` 表示合成会话已结束。



error `event`
请求校验或鉴权失败时，HTTP 错误正文包含此事件。详见[同步语音合成错误码](https://docs.volcengine.com/docs/doubao-voice/seed-tts-3-0-errors)。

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





## API examples

### 不带字幕时间戳

#### cURL

请求示例

```bash
curl -fNsS 'https://voice.cn-beijing.volces.com/api/v3/text-to-speech/multi_female_tuanzi_v3_uranus_bigtts/streaming' \
  -H 'X-Api-Key: <your-api-key>' \
  -H 'Content-Type: application/json' \
  -d '{
  "text": "你好，欢迎使用语音合成。",
  "model_id": "doubao-seed-tts-3.0",
  "enable_subtitle": false
}' \
  | jq -r --unbuffered 'select(.event == "audio") | .audio' \
  | while IFS= read -r chunk; do
      printf '%s' "$chunk" | base64 --decode || exit 1
    done > speech.mp3
```

响应示例

```json
{"event":"ready","session_id":"<session_id>"}
{"event":"audio","audio":"<base64_audio_chunk_1>"}
{"event":"audio","audio":"<base64_audio_chunk_2>"}
{"event":"final","is_final":true,"reason":"TTS_STREAM_FINAL_REASON_CLOSED"}
```

#### Python

请求示例

```python
# python -m pip install requests
import base64
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import requests


def main():
    voice_id = "multi_female_tuanzi_v3_uranus_bigtts"
    url = f"https://voice.cn-beijing.volces.com/api/v3/text-to-speech/{voice_id}/streaming"
    headers = {"X-Api-Key": os.environ["VOLCENGINE_SPEECH_API_KEY"]}
    body = {"text": "你好，欢迎使用语音合成。", "model_id": "doubao-seed-tts-3.0", "enable_subtitle": False}

    with TemporaryDirectory(dir=".") as tmp, requests.post(
        url, headers=headers, json=body, stream=True, timeout=60
    ) as response:
        response.raise_for_status()
        partial = Path(tmp) / "speech.mp3"
        with partial.open("wb") as audio:
            finished = False
            for line in response.iter_lines():
                if not line.strip():
                    continue
                frame = json.loads(line)
                if frame["event"] == "audio":
                    audio.write(base64.b64decode(frame["audio"], validate=True))
                elif frame["event"] == "error":
                    raise RuntimeError(frame["error"])
                elif frame["event"] == "final":
                    finished = (frame["is_final"] is True
                                and frame["reason"] == "TTS_STREAM_FINAL_REASON_CLOSED")
            if not finished or not audio.tell():
                raise RuntimeError("音频流不完整")
        partial.replace("speech.mp3")


if __name__ == "__main__":
    main()
```

响应示例

```json
{"event":"ready","session_id":"<session_id>"}
{"event":"audio","audio":"<base64_audio_chunk_1>"}
{"event":"audio","audio":"<base64_audio_chunk_2>"}
{"event":"final","is_final":true,"reason":"TTS_STREAM_FINAL_REASON_CLOSED"}
```

#### Go

请求示例

```go
// 设置环境变量 VOLCENGINE_SPEECH_API_KEY，然后执行 go run request.go。
package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"io"
	"log"
	"net/http"
	"os"
	"time"
)

const (
	voiceID  = "multi_female_tuanzi_v3_uranus_bigtts"
	endpoint = "https://voice.cn-beijing.volces.com/api/v3/text-to-speech/" + voiceID + "/streaming"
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

func synthesize(endpoint, apiKey string) error {
	data, err := json.Marshal(map[string]any{
		"text":            "你好，欢迎使用语音合成。",
		"model_id":        "doubao-seed-tts-3.0",
		"enable_subtitle": false,
	})
	if err != nil {
		return err
	}
	req, err := http.NewRequest(http.MethodPost, endpoint, bytes.NewReader(data))
	if err != nil {
		return err
	}
	req.Header.Set("X-Api-Key", apiKey)
	req.Header.Set("Content-Type", "application/json")

	client := &http.Client{
		Timeout: time.Minute,
		CheckRedirect: func(*http.Request, []*http.Request) error {
			return http.ErrUseLastResponse
		},
	}
	response, err := client.Do(req)
	if err != nil {
		return err
	}
	defer response.Body.Close()
	if response.StatusCode != http.StatusOK {
		detail, err := io.ReadAll(io.LimitReader(response.Body, 4096))
		if err != nil {
			return fmt.Errorf("HTTP %s: read error response: %w", response.Status, err)
		}
		return fmt.Errorf("HTTP %s: %s", response.Status, detail)
	}

	audio, err := os.CreateTemp(".", ".speech-*.mp3")
	if err != nil {
		return err
	}
	defer os.Remove(audio.Name())
	defer audio.Close()

	if err := receiveAudio(response.Body, audio); err != nil {
		return err
	}
	if err := audio.Close(); err != nil {
		return err
	}
	return os.Rename(audio.Name(), "speech.mp3")
}

func receiveAudio(stream io.Reader, audio io.Writer) error {
	decoder := json.NewDecoder(stream)
	written := 0
	for {
		var frame streamEvent
		if err := decoder.Decode(&frame); err != nil {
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
			if !frame.IsFinal || frame.Reason != "TTS_STREAM_FINAL_REASON_CLOSED" || written == 0 {
				return fmt.Errorf("incomplete audio stream: final=%t, reason=%q, bytes=%d", frame.IsFinal, frame.Reason, written)
			}
			return nil
		}
	}
}
```

响应示例

```json
{"event":"ready","session_id":"<session_id>"}
{"event":"audio","audio":"<base64_audio_chunk_1>"}
{"event":"audio","audio":"<base64_audio_chunk_2>"}
{"event":"final","is_final":true,"reason":"TTS_STREAM_FINAL_REASON_CLOSED"}
```

### 带字幕时间戳

#### cURL

请求示例

```bash
curl -fNsS 'https://voice.cn-beijing.volces.com/api/v3/text-to-speech/multi_female_tuanzi_v3_uranus_bigtts/streaming' \
  -H 'X-Api-Key: <your-api-key>' \
  -H 'Content-Type: application/json' \
  -d '{
  "text": "你好，欢迎使用语音合成。",
  "model_id": "doubao-seed-tts-3.0",
  "enable_subtitle": true
}' \
  | tee >(jq -c --unbuffered 'select(.event == "alignment") | {text, words: [.words[] | {word, startTime, endTime}]}' > subtitles.jsonl) \
  | jq -r --unbuffered 'select(.event == "audio") | .audio' \
  | while IFS= read -r chunk; do
      printf '%s' "$chunk" | base64 --decode || exit 1
    done > speech.mp3
```

响应示例

```json
{"event": "ready", "session_id": "<session_id>"}
{"event": "audio", "audio": "<base64_audio>"}
{"event": "alignment", "text": "你好，欢迎使用语音合成。", "words": [{"word": "你", "startTime": 0.12, "endTime": 0.36}, {"word": "好", "startTime": 0.36, "endTime": 0.56}, {"word": "，", "startTime": 0.56, "endTime": 0.56}, {"word": "欢", "startTime": 0.6, "endTime": 0.76}, {"word": "迎", "startTime": 0.76, "endTime": 0.88}, {"word": "使", "startTime": 0.92, "endTime": 1.04}, {"word": "用", "startTime": 1.04, "endTime": 1.2}, {"word": "语", "startTime": 1.32, "endTime": 1.36}, {"word": "音", "startTime": 1.52, "endTime": 1.6}, {"word": "合", "startTime": 1.72, "endTime": 1.84}, {"word": "成", "startTime": 1.88, "endTime": 1.96}, {"word": "。", "startTime": 1.96, "endTime": 1.96}], "phonemes": []}
{"reason": "TTS_STREAM_FINAL_REASON_CLOSED", "is_final": true, "event": "final"}
```

#### Python

请求示例

```python
# python -m pip install requests
import base64
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import requests


def main():
    voice_id = "multi_female_tuanzi_v3_uranus_bigtts"
    url = f"https://voice.cn-beijing.volces.com/api/v3/text-to-speech/{voice_id}/streaming"
    headers = {"X-Api-Key": os.environ["VOLCENGINE_SPEECH_API_KEY"]}
    body = {"text": "你好，欢迎使用语音合成。", "model_id": "doubao-seed-tts-3.0", "enable_subtitle": True}

    with TemporaryDirectory(dir=".") as tmp, requests.post(
        url, headers=headers, json=body, stream=True, timeout=60
    ) as response:
        response.raise_for_status()
        partial = Path(tmp) / "speech.mp3"
        with partial.open("wb") as audio:
            finished = False
            for line in response.iter_lines():
                if not line.strip():
                    continue
                frame = json.loads(line)
                if frame["event"] == "audio":
                    audio.write(base64.b64decode(frame["audio"], validate=True))
                elif frame["event"] == "alignment":
                    print(frame["text"])
                    for word in frame["words"]:
                        print(f"  {word['startTime']:.3f}–{word['endTime']:.3f} s  {word['word']}")
                elif frame["event"] == "error":
                    raise RuntimeError(frame["error"])
                elif frame["event"] == "final":
                    finished = (frame["is_final"] is True
                                and frame["reason"] == "TTS_STREAM_FINAL_REASON_CLOSED")
            if not finished or not audio.tell():
                raise RuntimeError("音频流不完整")
        partial.replace("speech.mp3")


if __name__ == "__main__":
    main()
```

响应示例

```json
{"event": "ready", "session_id": "<session_id>"}
{"event": "audio", "audio": "<base64_audio>"}
{"event": "alignment", "text": "你好，欢迎使用语音合成。", "words": [{"word": "你", "startTime": 0.12, "endTime": 0.36}, {"word": "好", "startTime": 0.36, "endTime": 0.56}, {"word": "，", "startTime": 0.56, "endTime": 0.56}, {"word": "欢", "startTime": 0.6, "endTime": 0.76}, {"word": "迎", "startTime": 0.76, "endTime": 0.88}, {"word": "使", "startTime": 0.92, "endTime": 1.04}, {"word": "用", "startTime": 1.04, "endTime": 1.2}, {"word": "语", "startTime": 1.32, "endTime": 1.36}, {"word": "音", "startTime": 1.52, "endTime": 1.6}, {"word": "合", "startTime": 1.72, "endTime": 1.84}, {"word": "成", "startTime": 1.88, "endTime": 1.96}, {"word": "。", "startTime": 1.96, "endTime": 1.96}], "phonemes": []}
{"reason": "TTS_STREAM_FINAL_REASON_CLOSED", "is_final": true, "event": "final"}
```

#### Go

请求示例

```go
// 设置环境变量 VOLCENGINE_SPEECH_API_KEY，然后执行 go run with-timestamps.go。
package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"io"
	"log"
	"net/http"
	"os"
	"time"
)

const (
	voiceID  = "multi_female_tuanzi_v3_uranus_bigtts"
	endpoint = "https://voice.cn-beijing.volces.com/api/v3/text-to-speech/" + voiceID + "/streaming"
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
	data, err := json.Marshal(map[string]any{
		"text":            "你好，欢迎使用语音合成。",
		"model_id":        "doubao-seed-tts-3.0",
		"enable_subtitle": true,
	})
	if err != nil {
		return err
	}
	req, err := http.NewRequest(http.MethodPost, endpoint, bytes.NewReader(data))
	if err != nil {
		return err
	}
	req.Header.Set("X-Api-Key", apiKey)
	req.Header.Set("Content-Type", "application/json")

	client := &http.Client{
		Timeout: time.Minute,
		CheckRedirect: func(*http.Request, []*http.Request) error {
			return http.ErrUseLastResponse
		},
	}
	response, err := client.Do(req)
	if err != nil {
		return err
	}
	defer response.Body.Close()
	if response.StatusCode != http.StatusOK {
		detail, err := io.ReadAll(io.LimitReader(response.Body, 4096))
		if err != nil {
			return fmt.Errorf("HTTP %s: read error response: %w", response.Status, err)
		}
		return fmt.Errorf("HTTP %s: %s", response.Status, detail)
	}

	audio, err := os.CreateTemp(".", ".speech-*.mp3")
	if err != nil {
		return err
	}
	defer os.Remove(audio.Name())
	defer audio.Close()

	if err := receiveAudio(response.Body, audio); err != nil {
		return err
	}
	if err := audio.Close(); err != nil {
		return err
	}
	return os.Rename(audio.Name(), "speech.mp3")
}

func receiveAudio(stream io.Reader, audio io.Writer) error {
	decoder := json.NewDecoder(stream)
	written := 0
	for {
		var frame streamEvent
		if err := decoder.Decode(&frame); err != nil {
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
```

响应示例

```json
{"event": "ready", "session_id": "<session_id>"}
{"event": "audio", "audio": "<base64_audio>"}
{"event": "alignment", "text": "你好，欢迎使用语音合成。", "words": [{"word": "你", "startTime": 0.12, "endTime": 0.36}, {"word": "好", "startTime": 0.36, "endTime": 0.56}, {"word": "，", "startTime": 0.56, "endTime": 0.56}, {"word": "欢", "startTime": 0.6, "endTime": 0.76}, {"word": "迎", "startTime": 0.76, "endTime": 0.88}, {"word": "使", "startTime": 0.92, "endTime": 1.04}, {"word": "用", "startTime": 1.04, "endTime": 1.2}, {"word": "语", "startTime": 1.32, "endTime": 1.36}, {"word": "音", "startTime": 1.52, "endTime": 1.6}, {"word": "合", "startTime": 1.72, "endTime": 1.84}, {"word": "成", "startTime": 1.88, "endTime": 1.96}, {"word": "。", "startTime": 1.96, "endTime": 1.96}], "phonemes": []}
{"reason": "TTS_STREAM_FINAL_REASON_CLOSED", "is_final": true, "event": "final"}
```
