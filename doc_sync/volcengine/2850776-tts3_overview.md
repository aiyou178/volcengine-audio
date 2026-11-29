# 概述
语音合成大模型3.0 支持 100 多种语言和方言，各语种的参数取值见[语种列表](https://docs.volcengine.com/docs/doubao-voice/seed-tts-3-0-language-support)。
- 语音合成用 `language_code` 指定输出语种。使用复刻音色时，可以选择与录音不同的受支持语种。
- 声音复刻用 `language` 指定录音语种。
预置音色见[音色列表](https://docs.volcengine.com/docs/doubao-voice/voice-list-3-0-1)。

## 选择接口

| 场景 | 接口 | 方法与路径 |
| --- | --- | --- |
| 一次提交完整文本，逐步接收音频 | [单向流式语音合成（HTTP）](https://docs.volcengine.com/docs/doubao-voice/seed-tts-3-0-http-streaming) | `POST /api/v3/text-to-speech/{voice_id}/streaming` |
| 增量发送文本，并行接收音频 | [双向流式语音合成（WebSocket）](https://docs.volcengine.com/docs/doubao-voice/seed-tts-3-0-websocket) | `WSS /api/v3/text-to-speech/{voice_id}/streaming-input` |
| 上传语音样本，训练复刻音色 | [音色注册](https://docs.volcengine.com/docs/doubao-voice/seed-tts-3-0-voice-cloning-register) | `POST /api/v3/tts/voice_clone` |
| 查询音色训练状态 | [音色查询](https://docs.volcengine.com/docs/doubao-voice/seed-tts-3-0-voice-query) | `POST /api/v3/tts/get_voice` |
| 通过文字描述或角色图片设计音色 | [音色设计](https://docs.volcengine.com/docs/doubao-voice/seed-tts-3-0-voice-design-api) | `POST /api/v3/tts/voice_design` |



## 接入域名
接入域名为 `voice.cn-beijing.volces.com`。
双向流式语音合成使用 WSS，其他接口使用 HTTPS。

## 鉴权与准备
所有接口均使用 `X-Api-Key: <API_KEY>` 鉴权。将 `<API_KEY>` 替换为在控制台获取的[API Key](https://console.volcengine.com/speech/new/setting/apikeys?projectName=default)。

## 计费说明
按输入文本的字符数计费。

### 字符计算规则
- 汉字（包括日文汉字）每个计 2 个字符。
- 英文字母、希腊字母、日文平假名和片假名每个计 1 个字符。标点符号、特殊符号、空格和回车也各计 1 个字符。

### 计算示例
- `你好，world!` 中，2 个汉字计 4 个字符，加上 5 个英文字母和 2 个标点，共 11 个计费字符。
- `日本のアニメ` 中，汉字 `日本` 计 4 个字符，假名 `のアニメ` 计 4 个字符，共 8 个计费字符。
