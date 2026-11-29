# 同步语音合成错误码
- 单向流式（HTTP）的请求校验或鉴权失败时，读取 HTTP 状态码和 JSON 错误正文。
- 双向流式（WebSocket）在建连后以文本消息返回错误。
两种响应的顶层 `event` 都是 `error`，错误字段位于同级的 `error` 对象中。

## 错误字段

type `string`
错误类别。

code `string`
错误码。用于程序判断，不根据 message 文案分支。

message `string`
可读的诊断信息。

param `string | null`
触发错误的字段或字段路径。

request_id `string`
请求关联标识。

## 错误类型

| 类型 `type` | 类型说明 | HTTP 状态码 | 错误码 `code` |
| --- | --- | --- | --- |
| `validation_error` | 请求缺少必填参数，或参数的类型、取值或组合不符合接口要求。 | 400 | `invalid_parameters`、`missing_required_field`、`invalid_voice_id`、`invalid_voice_settings`、`unsupported_model`、`text_too_long`、`empty_text`、`invalid_text`、`invalid_output_format` |
| `invalid_request` | 请求结构或格式有误（如 JSON 无法解析或 `Content-Type` 不受支持），或请求体超过大小限制。 | 400 | `bad_request`、`malformed_json`、`invalid_content_type`、`request_too_large` |
| `authentication_error` | 服务端无法验证调用方身份，例如 `X-Api-Key` 请求头缺失、格式不正确，或 API Key 无效。 | 401 | `invalid_api_key`、`missing_api_key`、`invalid_authorization_header`、`unauthorized` |
| `payment_required` | 账户可用额度不足，无法完成本次合成请求。 | 402 | `insufficient_credits` |
| `authorization_error` | 已通过身份验证的账号缺少执行该操作或使用指定音色、模型所需的权限。 | 403 | `forbidden`、`insufficient_permissions`、`voice_access_denied`、`model_access_denied` |
| `not_found` | 服务端找不到请求中指定的音色、模型或发音词典。 | 404 | `voice_not_found`、`model_not_found`、`pronunciation_dictionary_not_found` |
| `rate_limit_error` | 请求频率或同时处理的请求数超过允许的上限。 | 429 | `rate_limit_exceeded`、`concurrent_limit_exceeded` |
| `internal_error` | 服务端处理合成请求时发生了意外的内部错误。 | 500 | `internal_error` |



## 常见错误码
下表按 `type` 列出设计中的常见错误码。

| 错误码 `code` | 类型 `type` | 原因 | 处理建议 |
| --- | --- | --- | --- |
| `invalid_parameters` | `validation_error` | 请求参数的类型、取值或组合不符合要求。 | 按接口定义检查请求参数。若 `param` 指明了字段，先修正该字段。 |
| `missing_required_field` | `validation_error` | 请求遗漏了必填字段。 | 根据 `param` 和接口定义补齐必填字段。 |
| `invalid_voice_id` | `validation_error` | 音色 ID 的格式不符合要求。 | 核对请求路径中的 `voice_id`，使用音色列表中或账号已有的音色 ID。 |
| `invalid_voice_settings` | `validation_error` | 音色设置中的参数或取值组合不符合要求。 | 检查 `voice_settings` 中各字段的类型、取值范围及组合。 |
| `unsupported_model` | `validation_error` | 当前接口不支持指定模型。 | 将 `model_id` 改为当前接口支持的模型 ID。 |
| `text_too_long` | `validation_error` | 合成文本超过长度限制。 | 缩短文本，或按句子拆分后分段合成。 |
| `empty_text` | `validation_error` | 传入的合成文本为空。 | 传入非空文本。双向流式请求请检查 `text` 事件的 `content`。 |
| `invalid_text` | `validation_error` | 文本内容或格式不符合输入要求。 | 按接口定义检查文本字段和输入格式。 |
| `invalid_output_format` | `validation_error` | 输出音频的格式或参数组合不受支持。 | 检查 `output_format` 中的格式、采样率和码率是否匹配。 |
| `bad_request` | `invalid_request` | 请求结构不符合接口要求。 | 检查请求方法、路径和请求体结构。 |
| `malformed_json` | `invalid_request` | 请求正文不是有效的 JSON。 | 检查 JSON 语法及字符转义。 |
| `invalid_content_type` | `invalid_request` | 请求的 `Content-Type` 缺失或不符合接口要求。 | 将 `Content-Type` 设为接口要求的值，并使用对应格式的请求体。 |
| `request_too_large` | `invalid_request` | 请求体大小超过接口上限。 | 减少请求体大小，或在接口允许时拆分提交。 |
| `invalid_api_key` | `authentication_error` | 提供的 API Key 无效。 | 从控制台获取有效的 [API Key](https://console.volcengine.com/speech/new/setting/apikeys?projectName=default)，再填入 `X-Api-Key` 请求头。 |
| `missing_api_key` | `authentication_error` | 请求未提供 `X-Api-Key`。 | 在 HTTP 请求或 WebSocket 握手请求中添加 `X-Api-Key` 请求头。 |
| `invalid_authorization_header` | `authentication_error` | 鉴权请求头的格式不符合要求。 | 确认请求头名称为 `X-Api-Key`，值为 API Key。 |
| `unauthorized` | `authentication_error` | 服务端未能验证调用方身份。 | 检查 API Key 是否有效，并确认它来自当前接入站点。 |
| `insufficient_credits` | `payment_required` | 账户可用额度不足。 | 检查计费账户的可用额度，补足后重试。 |
| `forbidden` | `authorization_error` | 当前账号无权执行此操作。 | 确认账号已开通当前接口所需的服务或功能。 |
| `insufficient_permissions` | `authorization_error` | 当前账号缺少此请求所需的权限。 | 核对请求涉及的权限，开通相应权限后重试。 |
| `voice_access_denied` | `authorization_error` | 当前账号无权使用指定音色。 | 使用账号有权调用的音色，或开通指定音色的使用权限。 |
| `model_access_denied` | `authorization_error` | 当前账号无权使用指定模型。 | 使用账号有权调用的模型，或开通指定模型的使用权限。 |
| `voice_not_found` | `not_found` | 服务端未找到指定音色。 | 核对 `voice_id`，确认所选音色在当前站点可用。 |
| `model_not_found` | `not_found` | 服务端未找到指定模型。 | 核对 `model_id`，使用当前站点公布的模型 ID。 |
| `pronunciation_dictionary_not_found` | `not_found` | 服务端未找到指定发音词典。 | 核对发音词典 ID，确认该词典仍存在。 |
| `rate_limit_exceeded` | `rate_limit_error` | 请求频率超过限制。 | 降低请求速率，延迟后重试，并逐步延长重试间隔。 |
| `concurrent_limit_exceeded` | `rate_limit_error` | 同时进行的请求数超过并发上限。 | 等待部分请求结束，再提交新的请求。 |
| `internal_error` | `internal_error` | 服务端处理请求时发生内部错误。 | 稍后重试。若持续出现，请提供 `request_id` 并联系技术支持。 |



## API examples

### 单向流式：参数错误

#### cURL

请求示例

```bash
curl 'https://voice.cn-beijing.volces.com/api/v3/text-to-speech/multi_female_tuanzi_v3_uranus_bigtts/streaming' \
  -H 'X-Api-Key: <your-api-key>' \
  -H 'Content-Type: application/json' \
  -d '{
  "text": 123,
  "model_id": "doubao-seed-tts-3.0"
}'
```

错误响应

```json
{
  "event": "error",
  "error": {
    "type": "validation_error",
    "code": "invalid_parameters",
    "message": "text is empty",
    "param": "",
    "request_id": "<request_id>"
  }
}
```

### 双向流式：空文本

#### JSON

请求示例

```json
{
  "event": "text",
  "content": ""
}
```

错误响应

```json
{
  "event": "error",
  "error": {
    "type": "validation_error",
    "code": "empty_text",
    "message": "text.content must be nonempty",
    "param": "text.content",
    "request_id": "<request_id>"
  }
}
```
