"""TTS 3.0 wire contracts from the tracked HTTP and WebSocket sources."""

import json
import re
from pathlib import Path

import pytest
from pydantic import ValidationError

from volcengine_audio import (
  TTS3ControlRequest,
  TTS3FinalReason,
  TTS3HTTPRequest,
  TTS3InitRequest,
  TTS3ServerEventType,
  TTS3TextRequest,
  encode_tts3_http_request,
  encode_tts3_request,
  parse_tts3_event,
  tts3_http_url,
  tts3_websocket_url,
)

SNAPSHOTS = Path(__file__).parents[1] / 'doc_sync/volcengine'


def official_examples():
  """Read provider JSONL frames and cURL JSON bodies without executing code."""
  requests = []
  events = []
  for name in (
    '2850788-tts3_http_streaming.md',
    '2850789-tts3_websocket.md',
    '2850790-tts3_errors.md',
  ):
    snapshot = (SNAPSHOTS / name).read_text()
    blocks = re.findall(r'```json\n(.*?)\n```', snapshot, re.S)
    assert blocks and all(block.strip() for block in blocks)
    for block in blocks:
      remaining = block.strip()
      while remaining:
        payload, offset = json.JSONDecoder().raw_decode(remaining)
        remaining = remaining[offset:].strip()
        if payload['event'] in set(TTS3ServerEventType):
          events.append(payload)
        elif not name.startswith('2850790'):
          requests.append(('websocket', payload))
    for block in re.findall(r'```bash\n(.*?)\n```', snapshot, re.S):
      for body in re.findall(r"-d '({.*?})'", block, re.S):
        payload = json.loads(body)
        # Error examples intentionally contain invalid requests.
        if name.startswith('2850788'):
          requests.append(('http', payload))
  assert len(requests) >= 10
  assert len(events) >= 20
  return requests, events


OFFICIAL_REQUESTS, OFFICIAL_EVENTS = official_examples()


@pytest.mark.parametrize(('transport', 'payload'), OFFICIAL_REQUESTS)
def test_official_requests_round_trip(transport, payload):
  encoded = (
    encode_tts3_request(payload)
    if transport == 'websocket'
    else encode_tts3_http_request(payload)
  )
  assert json.loads(encoded) == payload


@pytest.mark.parametrize('payload', OFFICIAL_EVENTS)
def test_official_server_events_round_trip(payload):
  event = parse_tts3_event(json.dumps(payload))
  assert (
    event.model_dump(mode='json', by_alias=True, exclude_unset=True) == payload
  )


def test_all_http_options_reach_complete_request():
  payload = {
    'text': '[happy]你好，欢迎来到北京。',
    'model_id': 'doubao-seed-tts-3.0',
    'language_code': 'zh-CN-x-sichuan',
    'output_format': {
      'format': 'mp3',
      'sample_rate': 24000,
      'bit_rate': 160000,
    },
    'voice_settings': {
      'speed': 0.5,
      'volume': 2.0,
      'pitch': 12,
      'instructions': ['四川话，自然温柔'],
      'similarity_boost': True,
      'dialect_boost': True,
    },
    'enable_subtitle': True,
    'pronunciation_dictionary': {
      'tone': ['北京/(bei3)(jing1)', 'omg/oh my god']
    },
    'session_id': 'conversation-1',
    'watermark': {
      'aigc_watermark': True,
      'aigc_metadata': {
        'enable': True,
        'content_producer': 'test',
        'produce_id': 'production-1',
        'content_propagator': 'test',
        'propagate_id': 'distribution-1',
      },
    },
    'text_normalization': False,
    'enable_markdown_filter': True,
    'silence_duration': 30000,
  }
  request = TTS3HTTPRequest.model_validate(payload)
  assert json.loads(encode_tts3_http_request(request)) == payload
  websocket = {
    key: value
    for key, value in payload.items()
    if key not in {'text', 'silence_duration'}
  }
  websocket['event'] = 'init'
  assert json.loads(encode_tts3_request(websocket)) == websocket


def test_defaults_minimal_inputs_and_model_instances():
  init = TTS3InitRequest()
  assert init.model_dump(
    mode='json', include={'model_id', 'language_code'}
  ) == {'model_id': 'doubao-seed-tts-3.0', 'language_code': 'auto'}
  assert encode_tts3_request(init) == '{"event":"init"}'
  assert json.loads(encode_tts3_request(TTS3TextRequest(content='你好'))) == {
    'event': 'text',
    'content': '你好',
  }
  for event in ('flush', 'interrupt', 'close'):
    assert json.loads(encode_tts3_request(TTS3ControlRequest(event=event))) == {
      'event': event
    }
  for payload in ({'text': '你好'}, {'ssml': '<speak>你好</speak>'}):
    assert json.loads(encode_tts3_http_request(payload)) == payload


@pytest.mark.parametrize(
  'payload',
  [
    {},
    {'text': ''},
    {'text': 123},
    {'text': 'x' * 10001},
    {'text': '你好', 'ssml': '<speak>你好</speak>'},
    {'ssml': ''},
    {'text': '你好', 'silence_duration': -1},
    {'text': '你好', 'silence_duration': 30001},
    {'text': '你好', 'voice_settings': {'speed': 0.49}},
    {'text': '你好', 'voice_settings': {'speed': 2.01}},
    {'text': '你好', 'voice_settings': {'volume': 0.49}},
    {'text': '你好', 'voice_settings': {'volume': 2.01}},
    {'text': '你好', 'voice_settings': {'pitch': -13}},
    {'text': '你好', 'voice_settings': {'pitch': 13}},
    {'text': '你好', 'output_format': {'format': 'wav'}},
    {'text': '你好', 'output_format': {'sample_rate': 96000}},
    {'text': '你好', 'output_format': {'bit_rate': 128000}},
    {
      'text': '你好',
      'output_format': {'format': 'ogg_opus', 'sample_rate': 24000},
    },
    {
      'text': '你好',
      'output_format': {'format': 'pcm', 'bit_rate': 64000},
    },
    {
      'text': '你好',
      'output_format': {
        'format': 'mp3',
        'sample_rate': 8000,
        'bit_rate': 160000,
      },
    },
  ],
)
def test_invalid_http_contracts_are_rejected(payload):
  with pytest.raises(ValidationError):
    encode_tts3_http_request(payload)


@pytest.mark.parametrize(
  'output_format',
  [
    {'format': 'ogg_opus'},
    {'format': 'ogg_opus', 'sample_rate': 48000, 'bit_rate': 160000},
    {'format': 'pcm', 'sample_rate': 44100},
    {'format': 'mp3', 'sample_rate': 8000, 'bit_rate': 64000},
  ],
)
def test_valid_audio_combinations_reach_request(output_format):
  payload = {'text': '你好', 'output_format': output_format}
  assert json.loads(encode_tts3_http_request(payload)) == payload


@pytest.mark.parametrize(
  'payload',
  [
    {'event': 'text', 'content': ''},
    {'event': 'text', 'text': 'wrong field'},
    {'event': 'response.create'},
    {'event': 'TaskRequest'},
    {'type': 'text', 'content': 'wrong discriminator'},
  ],
)
def test_invalid_websocket_frames_are_rejected(payload):
  with pytest.raises(ValidationError):
    encode_tts3_request(payload)


def test_audio_alignment_error_and_session_closure():
  assert parse_tts3_event(
    b'{"event":"audio","audio":"AAEC/w=="}'
  ).audio_bytes == (b'\x00\x01\x02\xff')
  alignment = {
    'event': 'alignment',
    'text': '你好',
    'words': [
      {'word': '你', 'startTime': 0.12, 'endTime': 0.36},
      {'word': '好', 'startTime': 0.36, 'endTime': 0.56},
    ],
    'phonemes': [],
  }
  event = parse_tts3_event(json.dumps(alignment))
  assert event.words[0].start_time == 0.12
  assert event.words[1].end_time == 0.56
  assert (
    event.model_dump(mode='json', by_alias=True, exclude_unset=True)
    == alignment
  )
  error = {
    'event': 'error',
    'error': {
      'type': 'validation_error',
      'code': 'empty_text',
      'message': 'Text cannot be empty',
      'param': 'content',
      'request_id': 'request-1',
    },
  }
  assert parse_tts3_event(json.dumps(error)).error.code == 'empty_text'
  for reason, closed in (
    (TTS3FinalReason.flushed, False),
    (TTS3FinalReason.closed, True),
    ('FUTURE_REASON', False),
  ):
    event = parse_tts3_event(
      json.dumps({'event': 'final', 'is_final': True, 'reason': reason})
    )
    assert event.is_session_closed is closed
  assert not parse_tts3_event('{"event":"future.event"}').is_session_closed
  assert not parse_tts3_event(
    json.dumps(
      {
        'event': 'final',
        'is_final': False,
        'reason': TTS3FinalReason.closed,
      }
    )
  ).is_session_closed


@pytest.mark.parametrize(
  ('builder', 'scheme', 'endpoint'),
  [
    (tts3_http_url, 'https', 'streaming'),
    (tts3_websocket_url, 'wss', 'streaming-input'),
  ],
)
def test_urls_keep_voice_identifiers_in_one_path_segment(
  builder, scheme, endpoint
):
  prefix = f'{scheme}://voice.cn-beijing.volces.com/api/v3/text-to-speech'
  voice = 'multi_female_tuanzi_v3_uranus_bigtts'
  assert builder(voice) == f'{prefix}/{voice}/{endpoint}'
  assert builder('clone/voice ?#') == (
    f'{prefix}/clone%2Fvoice%20%3F%23/{endpoint}'
  )
  with pytest.raises(ValueError, match='voice_id'):
    builder('')
