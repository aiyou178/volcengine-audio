import orjson
import pytest
from pydantic import ValidationError

from volcengine_audio import (
  SeedRealtimeResponse,
  encode_seed_realtime_request,
  parse_seed_realtime_event,
)


def test_seed_realtime_session_and_version():
  session = {
    'audio': {
      'input': {'format': {'type': 'pcm', 'rate': 16000}},
      'output': {
        'format': {'type': 'pcm_s16le', 'rate': 24000},
        'voice': 'multi_female_tuanzi_v3_uranus_bigtts',
      },
    },
    'video': {'frame_format': 'JPEG', 'frame_rate': 2},
  }
  assert orjson.loads(
    encode_seed_realtime_request(
      {
        'type': 'session.create',
        'session': session,
      }
    )
  ) == {
    'type': 'session.create',
    'session': {'model': '1.3.0.0', **session},
  }
  with pytest.raises(ValidationError):
    encode_seed_realtime_request(
      {
        'type': 'session.create',
        'session': {'model': '1.2.6.1'},
      }
    )


@pytest.mark.parametrize(
  'frame',
  [
    {'type': 'input_audio_mute.commit'},
    {'type': 'input_audio_unmute.commit'},
    {'type': 'response.cancel'},
    {'type': 'session.close'},
    {'type': 'input_image_buffer.append', 'image': 'AA==', 'frame_id': 'f1'},
    {'type': 'speech_text_buffer.replacement.append', 'text': '公开回复'},
    {'type': 'speech_text_buffer.replacement.commit', 'event_id': 'read-1'},
    {
      'type': 'conversation.item.create',
      'items': [
        {
          'role': 'tool',
          'call_id': call,
          'content': [{'type': 'input_text', 'text': '{"status":"completed"}'}],
        }
        for call in ['call-1', 'call-2']
      ],
    },
  ],
)
def test_seed_realtime_request_keeps_wire_fields(frame):
  assert orjson.loads(encode_seed_realtime_request(frame)) == frame


def test_seed_realtime_response_lifecycle_and_usage():
  for kind in ['response.created', 'response.canceled']:
    event = parse_seed_realtime_event(
      orjson.dumps(
        {
          'type': kind,
          'event_id': 'native-event',
          'question_id': 'spoken-turn',
        }
      )
    )
    assert event.question_id == 'spoken-turn'
    assert event.type == kind
    assert not event.response_id
  usage = {
    'total_tokens': 12710,
    'input_tokens': 6777,
    'output_tokens': 215,
    'input_token_details': {
      'text_tokens': 4155,
      'audio_tokens': 72,
      'image_tokens': 2550,
      'cached_tokens': 5718,
      'cached_tokens_details': {'text_tokens': 5718},
    },
    'duration_details': {
      'vision_duration_ms': 12000,
      'audio_duration_ms': 2000,
    },
  }
  event = parse_seed_realtime_event(
    orjson.dumps(
      {
        'type': 'response.done',
        'event_id': 'end',
        'response': {'usage': usage},
      }
    )
  )
  assert isinstance(event.response, SeedRealtimeResponse)
  assert event.response.model_dump(exclude_unset=True) == {'usage': usage}
  assert not event.question_id
