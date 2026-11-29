# TTS 3.0 schema audit — 2026-11-29

The authoritative snapshots and source timestamps are recorded in
[`manifest.json`](../doc_sync/volcengine/manifest.json). TTS 3.0 synthesis uses
`voice.cn-beijing.volces.com` and `X-Api-Key`. The HTTP API returns JSONL;
the WebSocket API exchanges JSON text frames. Neither uses legacy TTS V3
binary framing or the `seed-tts-1.0`/`seed-tts-2.0` resource-ID mapping.

## Sources and coverage

| Official source ID | Contract | SDK mapping |
| --- | --- | --- |
| `2850776` | Overview, domain, authentication, interface selection | Endpoint helpers; caller-owned authentication |
| `2850788` | Complete text/SSML input, shared options, trailing silence, JSONL events | `TTS3HTTPRequest`, `encode_tts3_http_request`, `parse_tts3_event` |
| `2850789` | Init, incremental text, flush/interrupt/close, JSON responses | `TTS3InitRequest`, `TTS3TextRequest`, `TTS3ControlRequest`, `encode_tts3_request` |
| `2851033` | Current 3.0 voice IDs and capabilities | Open `voice_id` inputs to URL helpers |
| `2850787` | Language/dialect codes and subtitle support | Open `TTS3Config.language_code`; documented capability checks remain caller-owned |
| `2850790` | HTTP status/error types and nested error payload | `TTS3Error`, `TTS3Event.error`; transport preserves HTTP status |
| `2499930` | Model/version compatibility | Separate 3.0 schemas with `doubao-seed-tts-3.0` default |
| `2841631` | Inline expression tags and usage guidance | Input text is preserved without rewriting tags |

All shared request fields are modeled: model/language/session IDs,
output format, voice settings, subtitles, pronunciation dictionary,
watermark/provenance, text normalization and Markdown filtering.
HTTP requires exactly one of `text` (up to 10000 characters) or `ssml`;
WebSocket text events use nonempty `content`. Encoders serialize supplied
settings without injecting optional defaults.

`TTS3OutputFormat` enforces the documented codec combinations: MP3/PCM sample
rates from 8000 through 48000 Hz, Opus at 48000 Hz, no PCM bit rate, and
64000 bps for MP3 at 8000 Hz. Voice speed and volume use 0.5–2.0 multipliers;
pitch uses -12..12. These differ from legacy TTS's percentage-like fields.

Response parsing retains ready/audio/alignment/final/error events, nested
error details, seconds-based `startTime`/`endTime` aliases and opaque phonemes.
Audio remains Base64 on the wire and can be decoded through `audio_bytes`.
Unknown event names and final reasons remain strings.

## Lifecycle and evidence limits

- A `TTS_STREAM_FINAL_REASON_FLUSHED` event ends a batch. Alignment may follow
  that event. Only `TTS_STREAM_FINAL_REASON_CLOSED` ends the synthesis session;
  `is_session_closed` checks the event, `is_final` and reason together.
- One HTTP byte chunk can contain a partial JSONL line or several lines.
  Consumers must buffer/split complete lines before `parse_tts3_event`, and
  must keep receiving WebSocket events until session closure.
- Authentication, network I/O, retries, playback buffers, cancellation and
  cleanup belong to the caller. The SDK does not implement a transport.
- Post-interrupt event availability is not confirmed by the provider docs.
  No client-side state machine or automatic replay is inferred.
- Voice registration, voice query and voice design links appear in the overview.
  They describe separate voice-management APIs outside this synthesis update;
  unresolved named links remain visible in the manifest.
- The model table mixes current 3.0 and historical 2.0 descriptions. Use the
  explicit 3.0 request/response sources for wire names and constraints.
- All official JSON/JSONL response examples and valid WebSocket requests are
  consumed directly from snapshots for exact round trips. HTTP cURL request
  bodies are parsed as data. Invalid examples from the error source are tested
  as rejections, without executing provider demos or requiring credentials.
- Tests establish local schema and serialization behavior. They do not
  establish provider-live synthesis, voice access or account billing.
