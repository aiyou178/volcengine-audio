"""Tests for volcengine_audio.tts module."""

import gzip
import struct

import orjson
import pytest

from volcengine_audio import (
  CompressionMethod,
  EventReceive,
  EventSend,
  MessageType,
  SerializationMethod,
  TTSAudioFormat,
  TTSBigmodelModelType,
  TTSBigmodelResourceType,
  RequestConfig,
  TTSSubtitlePayload,
  TTSReqParams,
  TTSTimedWord,
  VolcengineTTSFunctions,
  VolcengineTTSBidirectionRequest,
  VolcengineTTSRequest,
  validate_tts_resource_model_mapping,
)


def _decode_session_frame(payload: bytes) -> tuple[int, str, dict]:
  """Read the documented session frame independently of its generator."""
  assert payload[:4] == b'\x11\x14\x10\x00'
  event, session_size = struct.unpack('>II', payload[4:12])
  session_end = 12 + session_size
  session = payload[12:session_end].decode()
  size = struct.unpack('>I', payload[session_end : session_end + 4])[0]
  assert len(payload) == session_end + 4 + size
  return event, session, orjson.loads(payload[session_end + 4 :])


class TestTTSReqParamsSchema:
  """Test TTS request schema alignment with Volcengine docs."""

  @pytest.mark.parametrize(
    ('format_', 'wire_format', 'options', 'scale', 'timing'),
    [
      (TTSAudioFormat.mp3, 'mp3', {}, 4, False),
      (
        TTSAudioFormat.wav,
        'wav',
        {'enable_timestamp': True, 'emotion_scale': 1},
        1,
        True,
      ),
      (
        TTSAudioFormat.pcm,
        'pcm',
        {
          'enable_subtitle': True,
          'enable_timestamp': False,
          'emotion_scale': 5,
        },
        5,
        True,
      ),
      (
        TTSAudioFormat.ogg_opus,
        'ogg_opus',
        {'enable_timestamp': True, 'enable_subtitle': False},
        4,
        True,
      ),
      (
        TTSAudioFormat.mp3,
        'mp3',
        {'enable_timestamp': True, 'enable_subtitle': True},
        4,
        True,
      ),
    ],
  )
  def test_audio_options_reach_complete_task_frame(
    self, format_, wire_format, options, scale, timing
  ):
    """Doc1329505: codec selection and timing options survive framing."""
    assert wire_format in TTSAudioFormat.list()
    audio = TTSReqParams.AudioParams(format=format_, **options)
    frame = VolcengineTTSFunctions.task_request_payload(
      'audio-session',
      '欢迎。',
      'zh_female_test',
      audio.model_dump(mode='json'),
    )
    assert _decode_session_frame(frame) == (
      200,
      'audio-session',
      {
        'event': 200,
        'namespace': 'BidirectionalTTS',
        'req_params': {
          'text': '欢迎。',
          'speaker': 'zh_female_test',
          'audio_params': {
            'format': wire_format,
            'sample_rate': 24000,
            'bit_rate': None,
            'emotion': None,
            'emotion_scale': scale,
            'speech_rate': 0,
            'loudness_rate': 0,
            'enable_timestamp': timing,
            'enable_subtitle': timing,
          },
        },
      },
    )

  def test_additions_serializes_aigc_metadata_and_new_fields(self):
    """additions should serialize to JSON string with new doc fields."""
    additions = TTSReqParams.Additions(
      disable_markdown_filter=True,
      latex_parser='v2',
      use_tag_parser=True,
      cache_config=TTSReqParams.Additions.CacheConfig(),
      aigc_meta=TTSReqParams.Additions.AIGCMetadata(
        enable=True,
        content_producer='producer',
        produce_id='produce-id',
        content_propagator='propagator',
        propagate_id='propagate-id',
      ),
    )
    req = TTSReqParams(speaker='zh_female_test', additions=additions)
    dumped = req.model_dump()

    assert isinstance(dumped['additions'], str)
    additions_dump = orjson.loads(dumped['additions'])

    assert additions_dump['latex_parser'] == 'v2'
    assert additions_dump['use_tag_parser'] is True
    assert additions_dump['cache_config']['use_segment_cache'] is True
    assert additions_dump['aigc_metadata'] == {
      'enable': True,
      'content_producer': 'producer',
      'produce_id': 'produce-id',
      'content_propagator': 'propagator',
      'propagate_id': 'propagate-id',
    }
    assert 'aigc_meta' not in additions_dump

  def test_latex_parser_requires_disable_markdown_filter(self):
    """latex_parser=v2 should require disable_markdown_filter=true."""
    with pytest.raises(ValueError, match='latex_parser=v2'):
      TTSReqParams.Additions(latex_parser='v2')

  def test_tts_subtitle_server_frame_preserves_complete_timing_payload(self):
    """Decode a subtitle event rather than inspecting a TypedDict literal."""
    word: TTSTimedWord = {
      'confidence': 0.9,
      'startTime': 0.1,
      'endTime': 0.3,
      'word': 'hello',
    }
    payload: TTSSubtitlePayload = {
      'phonemes': [],
      'text': 'hello',
      'words': [word],
    }

    encoded = orjson.dumps(payload)
    session = b'subtitle-session'
    frame = (
      b'\x11\x94\x10\x00'
      + struct.pack('>II', 364, len(session))
      + session
      + struct.pack('>I', len(encoded))
      + encoded
    )
    event, session_id, decoded = (
      VolcengineTTSFunctions.extract_response_payload(frame)
    )
    assert event is EventReceive.TTSSubtitle
    assert (session_id, decoded) == ('subtitle-session', payload)

  @pytest.mark.parametrize(
    ('resource_id', 'model', 'wire_model'),
    [
      ('seed-tts-1.0', None, None),
      ('seed-tts-1.0', TTSBigmodelModelType.seed_tts_1_1, 'seed-tts-1.1'),
      (
        'seed-tts-1.0-concurr',
        TTSBigmodelModelType.seed_tts_1_1,
        'seed-tts-1.1',
      ),
      (
        'seed-icl-1.0-concurr',
        TTSBigmodelModelType.seed_tts_1_1,
        'seed-tts-1.1',
      ),
      (
        'seed-tts-2.0',
        TTSBigmodelModelType.seed_tts_2_0_expressive,
        'seed-tts-2.0-expressive',
      ),
      (
        'seed-tts-2.0',
        TTSBigmodelModelType.seed_tts_2_0_standard,
        'seed-tts-2.0-standard',
      ),
      (
        'seed-icl-2.0',
        TTSBigmodelModelType.seed_tts_2_0_expressive,
        'seed-tts-2.0-expressive',
      ),
      (
        'seed-icl-2.0',
        TTSBigmodelModelType.seed_tts_2_0_standard,
        'seed-tts-2.0-standard',
      ),
    ],
  )
  def test_resource_model_selection_reaches_complete_start_session_frame(
    self, resource_id, model, wire_model
  ):
    """Consume documented resource IDs and serialize their selected model."""
    validate_tts_resource_model_mapping(
      TTSBigmodelResourceType(resource_id), model
    )
    request = VolcengineTTSBidirectionRequest.ReqParams(
      text='你好', speaker='test-speaker', model=model
    )
    frame = VolcengineTTSFunctions.start_session_payload(
      'model-session',
      request.model_dump(mode='json', exclude_none=True),
      {'uid': 'test-user'},
    )
    expected = {
      'speaker': 'test-speaker',
      'audio_params': {
        'format': 'mp3',
        'sample_rate': 24000,
        'emotion_scale': 4,
        'speech_rate': 0,
        'loudness_rate': 0,
        'enable_timestamp': False,
        'enable_subtitle': False,
      },
      'text': '你好',
    }
    if wire_model is not None:
      expected['model'] = wire_model
    assert _decode_session_frame(frame) == (
      100,
      'model-session',
      {
        'req_params': expected,
        'namespace': 'BidirectionalTTS',
        'event': 100,
        'user': {'uid': 'test-user'},
      },
    )

  @pytest.mark.parametrize(
    ('resource', 'model', 'message'),
    [
      (
        TTSBigmodelResourceType.seed_tts_1_0,
        TTSBigmodelModelType.seed_tts_2_0_standard,
        'seed-tts-1.0 is not compatible with seed-tts-2.0-standard',
      ),
      (
        TTSBigmodelResourceType.seed_tts_2_0,
        TTSBigmodelModelType.seed_tts_1_1,
        'seed-tts-2.0 is not compatible with seed-tts-1.1',
      ),
      (
        TTSBigmodelResourceType.seed_tts_1_0_concurr,
        TTSBigmodelModelType.seed_tts_2_0_expressive,
        'seed-tts-1.0-concurr is not compatible with seed-tts-2.0-expressive',
      ),
      (
        TTSBigmodelResourceType.voice_clone_1_0_concurr,
        TTSBigmodelModelType.seed_tts_2_0_standard,
        'seed-icl-1.0-concurr is not compatible with seed-tts-2.0-standard',
      ),
    ],
  )
  def test_resource_model_mapping_rejects_invalid_pairs(
    self, resource, model, message
  ):
    """Invalid 1.0/2.0 resource-model combinations should fail validation."""
    with pytest.raises(ValueError) as exc:
      validate_tts_resource_model_mapping(resource, model)
    assert exc.value.args == (
      f'Invalid TTS resource_id/model mapping: {message}',
    )

  def test_extra_param_parses_json_and_validates_markdown_dependency(self):
    """RequestConfig extra_param should accept JSON strings and validate flags."""
    extra = RequestConfig.ExtraParam.model_validate(
      '{"disable_markdown_filter":true,"enable_latex_tn":true}'
    )

    assert extra.model_dump() == (
      '{"disable_markdown_filter":true,"enable_latex_tn":true}'
    )
    with pytest.raises(ValueError, match='enable_latex_tn requires'):
      RequestConfig.ExtraParam(
        disable_markdown_filter=False,
        enable_latex_tn=True,
      )

  def test_bidirectional_mix_speaker_validates_factor_sum(self):
    """Mixed speaker config should require factors to sum to one."""
    valid = VolcengineTTSBidirectionRequest.ReqParams.MixSpeaker(
      speakers=[
        VolcengineTTSBidirectionRequest.ReqParams.MixSpeaker.Speaker(
          source_speaker='speaker-a',
          mix_factor=0.4,
        ),
        VolcengineTTSBidirectionRequest.ReqParams.MixSpeaker.Speaker(
          source_speaker='speaker-b',
          mix_factor=0.6,
        ),
      ]
    )

    assert sum(speaker.mix_factor for speaker in valid.speakers) == 1.0
    with pytest.raises(ValueError, match='mix_factor sum'):
      VolcengineTTSBidirectionRequest.ReqParams.MixSpeaker(
        speakers=[
          VolcengineTTSBidirectionRequest.ReqParams.MixSpeaker.Speaker(
            source_speaker='speaker-a',
            mix_factor=0.2,
          )
        ]
      )

  def test_additions_rejects_latex_without_markdown_filter(self):
    """LaTeX normalization must not bypass the required markdown setting."""
    with pytest.raises(ValueError, match='enable_latex_tn requires'):
      TTSReqParams.Additions(
        disable_markdown_filter=False,
        enable_latex_tn=True,
      )

  def test_prepare_request_and_payload_builders_emit_real_frames(self):
    """TTS helpers should encode JSON/GZIP request and event frames."""
    request = VolcengineTTSRequest(
      app={'token': 'token'},
      user={'uid': 'user'},
      audio={'voice_type': 'voice', 'encoding': TTSAudioFormat.mp3},
      request={'reqid': 'req-1', 'text': 'hello'},
    )
    plain = VolcengineTTSFunctions.prepare_request(request, compression=False)
    compressed = VolcengineTTSFunctions.prepare_request(
      request.model_dump(),
      compression=True,
    )
    task_payload = VolcengineTTSFunctions.task_request_payload(
      'session-1',
      'hello',
      'speaker',
      {'format': 'mp3'},
    )

    plain_size = int.from_bytes(plain[4:8], 'big')
    compressed_size = int.from_bytes(compressed[4:8], 'big')
    assert plain[:4] == b'\x11\x10\x10\x00'
    assert compressed[:4] == b'\x11\x10\x11\x00'
    assert orjson.loads(plain[8 : 8 + plain_size])['request']['text'] == 'hello'
    assert (
      orjson.loads(gzip.decompress(compressed[8 : 8 + compressed_size]))[
        'request'
      ]['text']
      == 'hello'
    )

    event = struct.unpack('>I', task_payload[4:8])[0]
    session_len = struct.unpack('>I', task_payload[8:12])[0]
    session_id = task_payload[12 : 12 + session_len].decode()
    meta_start = 12 + session_len
    meta_len = struct.unpack('>I', task_payload[meta_start : meta_start + 4])[0]
    meta = orjson.loads(
      task_payload[meta_start + 4 : meta_start + 4 + meta_len]
    )
    assert event == EventSend.TaskRequest.value
    assert session_id == 'session-1'
    assert meta['req_params']['speaker'] == 'speaker'

  def test_tts_payload_helpers_cover_connection_and_session_events(self):
    """TTS event helpers should produce documented event ids and metadata."""

    def decode_event(payload: bytes) -> tuple[int, dict]:
      event = struct.unpack('>I', payload[4:8])[0]
      if struct.unpack('>I', payload[8:12])[0] == len(payload) - 12:
        meta_start = 8
      else:
        session_len = struct.unpack('>I', payload[8:12])[0]
        meta_start = 12 + session_len
      meta_len = struct.unpack('>I', payload[meta_start : meta_start + 4])[0]
      meta = orjson.loads(payload[meta_start + 4 : meta_start + 4 + meta_len])
      return event, meta

    assert decode_event(VolcengineTTSFunctions.start_connection_payload()) == (
      EventSend.StartConnection.value,
      {},
    )
    start_session = VolcengineTTSFunctions.start_session_payload(
      'session-1',
      {'speaker': 'speaker'},
      {'uid': 'user'},
    )
    assert decode_event(start_session) == (
      EventSend.StartSession.value,
      {
        'event': EventSend.StartSession.value,
        'namespace': 'BidirectionalTTS',
        'req_params': {'speaker': 'speaker'},
        'user': {'uid': 'user'},
      },
    )
    assert decode_event(VolcengineTTSFunctions.finish_session_payload('s')) == (
      EventSend.FinishSession.value,
      {},
    )
    assert decode_event(VolcengineTTSFunctions.cancel_session_payload('s')) == (
      EventSend.CancelSession.value,
      {},
    )
    assert decode_event(VolcengineTTSFunctions.finish_connection_payload()) == (
      EventSend.FinishConnection.value,
      {},
    )

  def test_extract_response_payload_handles_json_raw_errors_and_edge_cases(
    self,
  ):
    """TTS response parser should decode realistic server frames."""

    def frame(
      event: int,
      payload: bytes,
      *,
      serialization: SerializationMethod = SerializationMethod.JSON,
      message_type: MessageType = MessageType.FULL_SERVER_RESPONSE,
    ) -> bytes:
      header = bytes(
        [
          0x11,
          (message_type.value << 4) | 0b0100,
          (serialization.value << 4) | CompressionMethod.NONE.value,
          0,
        ]
      )
      session = b'session-1'
      return (
        header
        + struct.pack('>I', event)
        + struct.pack('>I', len(session))
        + session
        + struct.pack('>I', len(payload))
        + payload
      )

    json_payload = orjson.dumps({'status_code': 200})
    raw_payload = b'audio'
    sentence_payload = b'invalid-json-by-design'
    bad_json_payload = b'{not-json'
    unknown_protocol = bytearray(
      frame(EventReceive.SessionFinished.value, json_payload)
    )
    unknown_protocol[0] = 0x21
    mismatch_header_size = bytearray(
      frame(EventReceive.SessionFinished.value, json_payload)
    )
    mismatch_header_size[0] = 0x12
    unknown_event = frame(123456, json_payload)

    assert VolcengineTTSFunctions.extract_response_payload(
      frame(EventReceive.SessionFinished.value, json_payload)
    ) == (EventReceive.SessionFinished, 'session-1', {'status_code': 200})
    assert VolcengineTTSFunctions.extract_response_payload(
      frame(
        EventReceive.TTSSentenceStart.value,
        sentence_payload,
      )
    ) == (EventReceive.TTSSentenceStart, 'session-1', sentence_payload)
    assert VolcengineTTSFunctions.extract_response_payload(
      frame(
        EventReceive.TTSSentenceEnd.value,
        sentence_payload,
      )
    ) == (EventReceive.TTSSentenceEnd, 'session-1', sentence_payload)
    assert VolcengineTTSFunctions.extract_response_payload(
      frame(
        EventReceive.TTSResponse.value,
        raw_payload,
        serialization=SerializationMethod.RAW,
      )
    ) == (EventReceive.TTSResponse, 'session-1', raw_payload)
    assert VolcengineTTSFunctions.extract_response_payload(
      frame(EventReceive.TTSEnded.value, b'')
    ) == (EventReceive.TTSEnded, 'session-1', b'')
    assert VolcengineTTSFunctions.extract_response_payload(
      bytes(unknown_protocol)
    ) == (
      EventReceive.SessionFinished,
      'session-1',
      {'status_code': 200},
    )
    assert VolcengineTTSFunctions.extract_response_payload(
      bytes(mismatch_header_size)
    ) == (
      EventReceive.SessionFinished,
      'session-1',
      {'status_code': 200},
    )
    assert VolcengineTTSFunctions.extract_response_payload(unknown_event) == (
      123456,
      'session-1',
      {'status_code': 200},
    )
    assert (
      VolcengineTTSFunctions.extract_response_payload(
        frame(EventReceive.SessionFinished.value, bad_json_payload)
      )
      is None
    )

    with pytest.raises(ValueError, match='data must be bytes'):
      VolcengineTTSFunctions.extract_response_payload('not bytes')
    with pytest.raises(ValueError, match='Data too short'):
      VolcengineTTSFunctions.extract_response_payload(b'\x11')
    with pytest.raises(NotImplementedError, match='Unsupported message type'):
      VolcengineTTSFunctions.extract_response_payload(
        frame(
          EventReceive.TTSResponse.value,
          b'',
          message_type=MessageType.AUDIO_ONLY_REQUEST,
        )
      )
    with pytest.raises(NotImplementedError, match='Unsupported serialization'):
      VolcengineTTSFunctions.extract_response_payload(
        frame(
          EventReceive.TTSResponse.value,
          b'protobuf',
          serialization=SerializationMethod.PROTOBUF,
        )
      )
