# Native Seeduplex schema audit — 2026-11-29

Scope: reconcile the native JSON API, not replace the legacy binary realtime
protocol. Source metadata, timestamps and hashes are in
[`manifest.json`](../doc_sync/volcengine/manifest.json). Native sources are
the [API](https://www.volcengine.com/docs/6561/2549778?lang=zh) and
[integration guide](https://www.volcengine.com/docs/6561/2549732?lang=zh).
All 16 sources were refreshed, including the separate TTS 3.0 sources recorded
in [its coverage audit](tts3-schema-audit.md). Native output documents `pcm_s16le`
alongside 32-bit `pcm`; instructions, internal prompts, history and tool-call
results share a 64K-token context. Legacy realtime search now defaults to `web`,
and the voice catalog documents expanded multilingual support, already modeled
by the TTS language-detection and explicit-language fields.
The current native API adds pronunciation dictionaries and output pitch under
`extension.tts.extra`. Both reach the encoded session frame. Its integration
guide now also specifies speech/noise RMS and SNR requirements.
`realtime.py` owns models/helpers; `protocol.py` owns native event names
and endpoint constants. No OpenAI, LiveKit, HTTP client or application dependency
is introduced into this SDK.

## Coverage

| Official surface | SDK mapping |
| --- | --- |
| Session create/update, restored ID, fixed model, instructions, audio, full tool replacement | `SeeduplexSessionRequest`, `SeeduplexSession`, `SeeduplexTool` |
| PCM/speech_opus 16 kHz input; 32-bit PCM/int16 PCM/Ogg Opus 24 kHz output; open voice IDs, speed/loudness -50..100 | `SeeduplexAudio`, input/output format models |
| ASR twopass, hotword/regex table IDs and names, inline hotwords/corrections | `SeeduplexExtension.asr`, reused typed StartSession fields |
| Location, QA/timestamps, audit, search, music, loudness normalization | `SeeduplexExtension.Dialog`; native search types custom/global override legacy defaults |
| Parenthesis filtering, eight dialects, five AIGC metadata fields, pronunciation rules, pitch -12..12 | `SeeduplexExtension.TTS`; `SeeduplexPronunciationDictionary`, `SeeduplexPostProcess` |
| Close, force endpoint, mute/unmute, native cancellation | `SeeduplexControlRequest` |
| Base64 audio append | `SeeduplexAudioRequest` |
| Greeting, streaming speech replacement append/commit | `SeeduplexSpeechRequest` |
| Context create/update/retrieve/delete | Four conversation request models with typed references, updates and text content |
| Every call in a completed FC batch, original call ID, arguments string | `SeeduplexFunctionCall`, `SeeduplexEvent.items` |
| Aggregated completed tool results | `SeeduplexConversationCreateRequest`, `SeeduplexToolResult`: role=tool, content[].type=input_text, content[].text |
| All 20 documented downstream event names | `SeeduplexServerEventType`; forward-compatible `SeeduplexEvent.type` |
| Session acknowledgements, ASR correlation/deltas/completion/failure, text/audio correlation and tts_type, context acknowledgements, cancellation | Typed fields and nested models on `SeeduplexEvent` |
| Top-level error status/message and nested transcription error type/code/message/param | `SeeduplexEvent`, `SeeduplexError` |
| response.done usage | Retained opaque dictionary; native docs do not specify counters |

`encode_seeduplex_request` validates all 15 documented upstream event names and
encodes one JSON text frame. It serializes only supplied settings, preserving
partial updates and explicit `tools: []`; it does not inject legacy defaults.
All official API JSON examples are parsed from the tracked snapshot and checked
for exact request/response round trips. Additional tests cover extension fields,
event inventory, unknown events, constraints, controls and rejected OpenAI-only
request types.

## Documentation inconsistencies and explicit boundaries

- `pronunciation_dict.tone` is labeled an object but its example and rule
  description specify an array of strings. The native dictionary validates
  at most 5000 rules, unique nonempty source words of at most nine characters,
  no whitespace in source words, and the source/replacement separator.
- `enable_user_query_exit` and the `response.output_audio.done` exit-code
  examples were removed from the native API. Existing fields remain accepted
  for compatibility, and `status_code` remains necessary for error events.
  Their removal from documentation does not prove live rejection of old input.
- Singing is documented only for the S2S full-duplex voice list; the four
  recommended voices have the strongest stated singing support. Voice IDs
  remain open, rather than freezing provider availability in an enum.
- The guide mentions an `output` result field once, but its tool-flow prose and
  API examples require `role: tool` with `content[].text`. The SDK uses that
  native shape. It does not implement `function_call_output` or `response.create`.
- The guide describes session-ID restoration through update; the API also
  documents ID on create. Both session request types support it.
- Several field labels say string for objects (`location`, dialog `extra`,
  AIGC metadata, ASR `context`); their child fields, concrete examples and the
  guide's StartSession compatibility rule specify structured objects. Hotword
  prose says `words`, while the example and existing SDK use `word`.
- The guide now specifies output configuration through `session.audio.output`.
  The existing typed StartSession-compatible extension remains available, but
  examples use native `session.audio`. Native output `pcm` is 32-bit;
  `pcm_s16le` is int16. Input `pcm` remains int16.
- Native usage counters are unspecified. Do not invent OpenAI counters or claim
  the legacy binary usage shape is a documented native contract.
- `2534847` is explicitly an old-console authentication reference, not a native
  schema source. Search API console/product links describe external services;
  this SDK models only the native search configuration. No credential/console
  documentation expansion was needed. The already tracked voice page covers
  voices; speaker IDs stay open for clones and future voices.
- Linked pages `1206007`/`155739` cover console-managed replacement/hotword
  tables; `1871062` shows console speech-instruction and context examples;
  `196768`/`2119699` cover console onboarding. None adds SDK fields beyond
  the tracked API sources. The linked FAQ `1305191` remains recorded as
  untracked. The historical named
  `/docs/DoubaoVoice/access-mustread` link requires JavaScript and is not
  resolved by the original numeric document-ID fetcher. The current named
  `access-must-read` link now resolves to the tracked integration guide through
  its manifest `document_code`.
- Official Go/Python/Web demo ZIPs and diagrams are linked in the snapshot.
  They are supplemental examples on volccdn, not silently imported as schema
  authority or executed. The documented API examples supply the tested payloads.
- Snapshot refresh renders the provider's rich-text zone graph, including
  folded fields, table cells, detached example panels and nested language tabs.
  Missing/cyclic or
  unvisited non-panel zones fail before replacing existing files. Only rendered
  `Result.Content`, never the raw API response/editor JSON, is tracked.

Transport pacing (20 ms/640 bytes for PCM16), keepalive/mute, acknowledgements,
reconnects, QA ordering/40-message initialization limits, timestamps, batching,
tool execution limits, deduplication and safe error handling remain consumer
responsibilities. The SDK does not execute tools, open sockets, fetch credentials
or claim provider-live acceptance from offline schema tests.
