"""Volcengine Text-to-Speech (TTS) schemas and utilities.

This module contains request/response models and helper functions for Volcengine's
TTS (Text-to-Speech) services, including bidirectional streaming TTS.
"""

import base64
import gzip
import logging
import struct
from enum import StrEnum
from typing import Annotated, Any, Literal, TypedDict
from urllib.parse import quote

import orjson
from pydantic import (
  AliasChoices,
  BaseModel,
  ConfigDict,
  Field,
  TypeAdapter,
  model_serializer,
  model_validator,
)

from .protocol import (
  CompressionMethod,
  EventReceive,
  EventSend,
  HeaderSize,
  MessageType,
  ProtocolVersion,
  SerializationMethod,
  TTS3FinalReason,
  TTS3_HOST,
)


class TTSBigmodelResourceType(StrEnum):
  """Volcengine bigmodel TTS resource types (bidirectional streaming)"""

  seed_tts_1_0 = 'seed-tts-1.0'
  """Bigmodel TTS 1.0 character-based"""
  seed_tts_1_0_concurr = 'seed-tts-1.0-concurr'
  """Bigmodel TTS 1.0 concurrent"""
  seed_tts_2_0 = 'seed-tts-2.0'
  """Bigmodel TTS 2.0 character-based"""
  voice_clone_1_0 = 'seed-icl-1.0'
  """Voice cloning 1.0, character-based"""
  voice_clone_1_0_concurr = 'seed-icl-1.0-concurr'
  """Voice cloning 1.0, concurrent"""
  voice_clone_2_0 = 'seed-icl-2.0'
  """Voice cloning 2.0, character-based"""


class TTSBigmodelModelType(StrEnum):
  """Volcengine TTS req_params.model values from the latest docs."""

  seed_tts_1_1 = 'seed-tts-1.1'
  """Improved 1.1 model with better quality and latency."""
  seed_tts_2_0_expressive = 'seed-tts-2.0-expressive'
  """2.0 expressive model with speech instruction QA and tag COT support."""
  seed_tts_2_0_standard = 'seed-tts-2.0-standard'
  """2.0 standard model with lower latency and no QA/COT support."""


TTS_RESOURCE_IDS_1_0 = frozenset(
  {
    TTSBigmodelResourceType.seed_tts_1_0,
    TTSBigmodelResourceType.seed_tts_1_0_concurr,
    TTSBigmodelResourceType.voice_clone_1_0,
    TTSBigmodelResourceType.voice_clone_1_0_concurr,
  }
)
TTS_RESOURCE_IDS_2_0 = frozenset(
  {
    TTSBigmodelResourceType.seed_tts_2_0,
    TTSBigmodelResourceType.voice_clone_2_0,
  }
)
TTS_MODELS_1_0 = frozenset({TTSBigmodelModelType.seed_tts_1_1})
TTS_MODELS_2_0 = frozenset(
  {
    TTSBigmodelModelType.seed_tts_2_0_expressive,
    TTSBigmodelModelType.seed_tts_2_0_standard,
  }
)


def validate_tts_resource_model_mapping(
  resource_id: TTSBigmodelResourceType,
  model: TTSBigmodelModelType | None,
) -> None:
  """Validate the supported mapping between resource ids and TTS models."""
  if model is None:
    return
  if resource_id in TTS_RESOURCE_IDS_1_0 and model in TTS_MODELS_1_0:
    return
  if resource_id in TTS_RESOURCE_IDS_2_0 and model in TTS_MODELS_2_0:
    return
  raise ValueError(
    'Invalid TTS resource_id/model mapping: '
    f'{resource_id} is not compatible with {model}'
  )


class OperationEnum(StrEnum):
  """TTS operation types"""

  query = 'query'
  submit = 'submit'


class AppConfig(BaseModel):
  """Application configuration for TTS"""

  appid: str | None = None
  token: str
  cluster: str | None = None


class UserConfig(BaseModel):
  """User configuration for TTS"""

  uid: str


class TTSAudioFormat(StrEnum):
  """Audio formats supported by TTS"""

  wav = 'wav'  # only ok for single sentence
  pcm = 'pcm'  # ok for continuous streaming
  mp3 = 'mp3'
  ogg_opus = 'ogg_opus'

  @classmethod
  def list(cls):
    return [item.value for item in cls]


class AudioConfig(BaseModel):
  """Audio configuration for TTS"""

  voice_type: str = Field(..., description='Voice type')
  encoding: TTSAudioFormat = TTSAudioFormat.mp3
  speed_ratio: float = Field(1.0, description='Speech rate', ge=0.8, le=2.0)


class RequestConfig(BaseModel):
  """Request configuration for TTS"""

  reqid: str = Field(..., description='Unique request ID, recommend using UUID')
  text: str = Field(
    ..., description='Text to synthesize', min_length=1, max_length=1024
  )
  operation: OperationEnum = Field(
    OperationEnum.submit, description='Streaming or not'
  )

  class ExtraParam(BaseModel):
    disable_markdown_filter: bool = Field(
      True, description='Enable markdown filter disable'
    )
    enable_latex_tn: bool = Field(False, description='Enable LaTeX formula TTS')

    @model_validator(mode='wrap')
    def check(self: str, handler):
      if isinstance(self, str):
        self = orjson.loads(self)
      self: BaseModel = handler(self)
      if self.enable_latex_tn and not self.disable_markdown_filter:
        raise ValueError('enable_latex_tn requires disable_markdown_filter')
      return self

    @model_serializer(mode='wrap')
    def dump_json(self, _):
      return orjson.dumps(
        {
          'disable_markdown_filter': self.disable_markdown_filter,
          'enable_latex_tn': self.enable_latex_tn,
        }
      ).decode()

  extra_param: ExtraParam = Field(default_factory=ExtraParam)


class VolcengineTTSRequest(BaseModel):
  """TTS request model for standard API"""

  app: AppConfig = Field(..., description='Application config')
  user: UserConfig = Field(..., description='User config')
  audio: AudioConfig = Field(..., description='Audio config')
  request: RequestConfig = Field(..., description='Request config')


class TTSReqParams(BaseModel):
  """TTS request parameters"""

  class AudioParams(BaseModel):
    format: TTSAudioFormat = Field(
      TTSAudioFormat.mp3, description='Audio encoding format'
    )
    sample_rate: Literal[8000, 16000, 22050, 24000, 32000, 44100, 48000] = (
      Field(24000, description='Audio sample rate')
    )
    bit_rate: int | None = Field(None, description='Audio bit rate, mp3 only')
    emotion: str | None = Field(
      None, description='Emotion, multi-emotion voice support'
    )
    emotion_scale: int = Field(
      4,
      description='Emotion intensity, only effective when emotion is set',
      ge=1,
      le=5,
    )
    speech_rate: int = Field(
      0, description='Speech rate, 100=2.0x, -50=0.5x', ge=-50, le=100
    )
    loudness_rate: int = Field(
      0, description='Volume, 100=max volume, -50=0.5x volume', ge=-50, le=100
    )
    enable_timestamp: bool = Field(
      False, description='Return word and phoneme timestamps'
    )
    enable_subtitle: bool = Field(
      False, description='Return sentence-level subtitle timestamps'
    )

    @model_validator(mode='after')
    def sync_timestamp_and_subtitle(self):
      """Enable both timestamp and subtitle when either one is requested."""
      if self.enable_timestamp or self.enable_subtitle:
        self.enable_timestamp = True
        self.enable_subtitle = True
      return self

  class Additions(BaseModel):
    """Additional TTS parameters"""

    enable_language_detector: bool = Field(
      False, description='Enable language detection'
    )
    disable_markdown_filter: bool = Field(
      False, description='Enable markdown parsing and filtering when true'
    )
    silence_duration: int = Field(
      0, description='Ending silence duration, in ms', ge=0, le=30000
    )
    disable_emoji_filter: bool = Field(
      False, description='Disable emoji filter'
    )
    mute_cut_threshold: str | None = Field(
      None, description='Silence detection threshold', pattern=r'^\d+$'
    )
    mute_cut_remain_ms: str | None = Field(
      None, description='Silence cutting remain time, in ms', pattern=r'^\d+$'
    )
    enable_latex_tn: bool = Field(False, description='Enable LaTeX formula TTS')
    latex_parser: Literal['', 'v2'] = Field(
      '', description='LaTeX parser mode, set "v2" to enable LID parsing'
    )
    max_length_to_filter_parenthesis: int = Field(
      100,
      description='Max length to filter parenthesis text, no filter if exceeded',
      ge=0,
      le=100,
    )
    explicit_language: str | None = Field(
      None, description='Explicit synthesis language'
    )
    context_language: str | None = Field(None, description='Reference language')
    unsupported_char_ratio_thresh: float = Field(
      0.3,
      ge=0.0,
      le=1.0,
      description='Unsupported char ratio threshold, error if exceeded',
    )
    aigc_watermark: bool = Field(
      False, description='Add audio rhythm watermark at end'
    )

    class AIGCMetadata(BaseModel):
      enable: bool = Field(False, description='Enable implicit watermark')
      content_producer: str = Field(
        '', description='TTS service provider name or code'
      )
      produce_id: str = Field('', description='Content production ID')
      content_propagator: str = Field(
        '', description='Content distribution service provider name or code'
      )
      propagate_id: str = Field('', description='Content distribution ID')

    AIGCMeta = AIGCMetadata

    aigc_metadata: AIGCMetadata | None = Field(
      None,
      description='Add metadata to audio header (implicit watermark), supports mp3/wav/ogg_opus',
      validation_alias=AliasChoices('aigc_metadata', 'aigc_meta'),
    )

    class CacheConfig(BaseModel):
      text_type: Literal[0, 1] = Field(
        1, description='Text type, 1=enable cache'
      )
      use_cache: bool = Field(True, description='Use cache')
      use_segment_cache: bool = Field(
        True,
        description='Use segment-level cache for better first packet latency',
      )

    cache_config: CacheConfig | None = Field(None, description='Cache config')

    class PostProcess(BaseModel):
      pitch: int = Field(0, description='Pitch', ge=-12, le=12)

    post_process: PostProcess | None = Field(
      None, description='Post-processing params'
    )

    context_texts: list[str] | None = Field(
      None,
      description='Speech instruction context, only first item is effective',
    )
    section_id: str = Field(
      '', description='Multi-turn context ID shared across serial TTS requests'
    )
    use_tag_parser: bool = Field(
      False, description='Enable speech tag COT parser'
    )

    @model_validator(mode='after')
    def check_markdown_dependent_options(self):
      if self.enable_latex_tn and not self.disable_markdown_filter:
        raise ValueError('enable_latex_tn requires disable_markdown_filter')
      if self.latex_parser == 'v2' and not self.disable_markdown_filter:
        raise ValueError('latex_parser=v2 requires disable_markdown_filter')
      return self

    @model_serializer(mode='wrap')
    def dump_json(self, handler):
      return orjson.dumps(handler(self)).decode()

  speaker: str = Field(..., description='Speaker')
  audio_params: AudioParams = Field(
    default_factory=AudioParams, description='Audio params'
  )
  additions: Additions | None = Field(None, description='User custom params')


class VolcengineTTSBidirectionRequest(BaseModel):
  """TTS request model for bidirectional streaming API"""

  class User(BaseModel):
    uid: str | None = Field(None, description='User UID')

  class ReqParams(TTSReqParams):
    text: str = Field(..., description='Text to synthesize')
    model: TTSBigmodelModelType | str | None = Field(
      None,
      description='Optional req_params.model value from the TTS docs',
    )

    class MixSpeaker(BaseModel):
      class Speaker(BaseModel):
        source_speaker: str = Field('', description='Voice type name')
        mix_factor: float = Field(0, description='Mix ratio', ge=0.0, le=1.0)

      speakers: list[Speaker] | None = Field(
        None, description='Mixed voice list'
      )

      @model_validator(mode='after')
      def check_mix_speaker(self):
        if self.speakers:
          mix_factor = sum(s.mix_factor for s in self.speakers)
          if mix_factor != 1.0:
            raise ValueError('mix_factor sum should be 1.0')
        return self

    mix_speaker: MixSpeaker | None = Field(
      None, description='Mixed voice config'
    )

  user: User | None = None
  event: EventSend | EventReceive
  req_params: ReqParams
  namespace: str = 'BidirectionalTTS'


class TTSSentenceStartResponse(BaseModel):
  """Response model for TTSSentenceStart event"""

  class TTSType(StrEnum):
    audit_content_risky = 'audit_content_risky'
    """Audit-flagged content audio"""
    chat_tts_text = 'chat_tts_text'
    """Customer text synthesis audio"""
    network = 'network'
    """Built-in network audio"""
    default = 'default'
    """Chat audio"""

  tts_type: TTSType | str = Field(
    TTSType.default,
    description='Synthesis audio type',
  )
  tts_task_id: str = Field(
    ..., description='TTS task ID for tracking and management'
  )
  model_type: str = Field(
    ..., description='Model type used for TTS, e.g., v3, v2'
  )
  enable_v3_loudness_balance: bool = Field(
    ..., description='Whether V3 loudness balance is enabled'
  )
  v3_loundness_params: str = Field(
    '', description='Parameters for V3 loudness balance, if applicable'
  )


class TTSSentenceEndResponse(BaseModel):
  """Response model for TTSSentenceEnd event"""

  silence_context: str = Field(...)
  speech_alignment_result: str = Field(...)
  text: str = Field(..., description='Text being synthesized')


class TTSTimedWord(TypedDict):
  """Single aligned word entry emitted in TTS timing metadata."""

  confidence: float
  endTime: float
  startTime: float
  word: str


class TTSSentenceEndPayload(TypedDict):
  """Payload emitted in sentence-end metadata."""

  phonemes: list[str]
  text: str
  words: list[TTSTimedWord]


class TTSSubtitlePayload(TypedDict):
  """Payload emitted in 2.0 async subtitle events."""

  phonemes: list[str]
  text: str
  words: list[TTSTimedWord]


class TTSEndResponse(BaseModel):
  """Response model for TTSEnded event"""

  no_content: bool = Field(
    True, description='Indicates if there is no content in the response'
  )


class VolcengineTTSFunctions:
  """Helper functions for Volcengine TTS API"""

  @staticmethod
  def prepare_request(
    submit_request_json: type[BaseModel] | dict, compression: bool = False
  ):
    """Prepare TTS request"""
    if not isinstance(submit_request_json, dict):
      submit_request_json = submit_request_json.model_dump()
    payload_bytes = orjson.dumps(submit_request_json)
    if compression:
      default_header = bytearray(b'\x11\x10\x11\x00')
      payload_bytes = gzip.compress(payload_bytes)
    else:
      default_header = bytearray(b'\x11\x10\x10\x00')

    full_client_request = bytearray(default_header)
    # payload size(4 bytes)
    full_client_request.extend((len(payload_bytes)).to_bytes(4, 'big'))
    # payload
    full_client_request.extend(payload_bytes)
    return full_client_request

  @staticmethod
  def task_request_payload(
    session_id: str, text: str, speaker: str, audio_params: dict
  ) -> bytes:
    """Create TaskRequest event payload"""
    req = {
      'event': EventSend.TaskRequest.value,
      'namespace': 'BidirectionalTTS',
      'req_params': {
        'text': text,
        'speaker': speaker,
        'audio_params': audio_params,
      },
    }
    return VolcengineTTSFunctions.calculate_payload(
      MessageType.FULL_CLIENT_REQUEST,
      EventSend.TaskRequest,
      session_id=session_id,
      request_meta=req,
    )

  @staticmethod
  def extract_response_payload(data: bytes) -> tuple:
    """Extract TTS response payload"""
    if not isinstance(data, bytes):
      logging.error('data must be bytes %s', data)
      raise ValueError('data must be bytes')
    # Parse header
    if len(data) < 8:
      raise ValueError('Data too short')

    # Extract protocol version and header size
    header_byte = data[0]
    protocol_version = (header_byte >> 4) & 0b1111
    header_size = header_byte & 0b1111

    # Check protocol version and header size
    try:
      protocol_version = ProtocolVersion(protocol_version)
    except ValueError:
      logging.warning('unknown protocol %r', protocol_version)
    else:
      if protocol_version != ProtocolVersion.V1:  # pragma: no cover
        logging.warning('Protocol version mismatch %s', protocol_version)

    try:
      header_size_value = HeaderSize(header_size)
    except ValueError:
      logging.warning('unknown header size %r', header_size)
    else:
      if header_size_value != HeaderSize.SIZE_4:  # pragma: no cover
        logging.warning('Header size mismatch %s', header_size_value)

    # Extract message type and specific flags
    message_type_byte = data[1]
    message_type = (message_type_byte >> 4) & 0b1111
    message_type = MessageType(message_type)

    # Extract serialization method and compression method
    serialization_byte = data[2]
    serialization_method = (serialization_byte >> 4) & 0b1111
    compression_method = serialization_byte & 0b1111
    compression_method = CompressionMethod(compression_method)

    # Reserved field (can be ignored)
    _reserved = data[3]

    # Parse optional fields
    optional_data = data[4:8]

    if message_type in (
      MessageType.FULL_SERVER_RESPONSE,
      MessageType.AUDIO_ONLY_RESPONSE,
      MessageType.FULL_CLIENT_REQUEST,
      MessageType.ERROR_INFORMATION,
    ):
      event_number = struct.unpack('>I', optional_data)[0]
    else:
      raise NotImplementedError(f'Unsupported message type: {message_type}')
    try:
      event = EventReceive(event_number)
    except ValueError:
      logging.warning('unknown event number %d', event_number)
      event = event_number

    # Extract session id
    session_end = 12 + struct.unpack('>I', data[8:12])[0]
    session_id = data[12:session_end].decode()

    # Extract payload
    # NOTICE: for sentence start and end, the payload length is calculated in unicode length, not bytes length
    payload = data[session_end + 4 :]

    if not payload:
      return event, session_id, payload
    # Deserialize based on serialization method (if JSON)
    serialization_method = SerializationMethod(serialization_method)
    if serialization_method == SerializationMethod.JSON:
      match event:
        case EventReceive.TTSSentenceStart:
          # NOTICE: invalid json
          return event, session_id, payload
        case EventReceive.TTSSentenceEnd:
          # NOTICE: invalid json
          return event, session_id, payload
        case _:
          try:
            return event, session_id, orjson.loads(payload)
          except Exception:
            logging.exception('json loads error: %s', payload)
    elif serialization_method == SerializationMethod.RAW:
      return event, session_id, payload
    else:
      raise NotImplementedError(
        f'Unsupported serialization method: {serialization_method}'
      )

  @staticmethod
  def calculate_payload(
    message_type: MessageType,
    event: EventSend,
    session_id: str | None = None,
    request_meta: dict | None = None,
  ) -> bytes:
    """Calculate payload for TTS request"""
    # Header
    header = [
      (ProtocolVersion.V1.value << 4)
      | HeaderSize.SIZE_4.value,  # Protocol version + header size
      (message_type.value << 4) | 0b0100,  # Message type + specific flags
      (SerializationMethod.JSON.value << 4)
      | CompressionMethod.NONE.value,  # Serialization method + compression
      0b00000000,  # Reserved
    ]
    payload = bytes(header)

    if event:
      event_number = event.value
      payload += struct.pack('>I', event_number)

    if session_id:
      # Session ID length and bytes
      session_id_bytes = session_id.encode()
      session_id_length = len(session_id_bytes)
      payload += struct.pack('>I', session_id_length)
      payload += session_id_bytes

    # Default minimal JSON, or fill in connection metadata
    request_meta = request_meta or {}
    request_meta = orjson.dumps(request_meta)
    request_meta_length = len(request_meta)
    payload += struct.pack('>I', request_meta_length)
    payload += request_meta

    return payload

  @staticmethod
  def start_connection_payload() -> bytes:
    """Create StartConnection event payload"""
    return VolcengineTTSFunctions.calculate_payload(
      MessageType.FULL_CLIENT_REQUEST, EventSend.StartConnection
    )

  @staticmethod
  def start_session_payload(
    session_id: str, req_params: dict, user_info: dict | None = None
  ) -> bytes:
    """Create StartSession event payload"""
    req = {
      'req_params': req_params,
      'namespace': 'BidirectionalTTS',
      'event': EventSend.StartSession.value,
    }
    if user_info:
      req['user'] = user_info
    return VolcengineTTSFunctions.calculate_payload(
      MessageType.FULL_CLIENT_REQUEST,
      EventSend.StartSession,
      session_id=session_id,
      request_meta=req,
    )

  @staticmethod
  def finish_session_payload(session_id: str) -> bytes:
    """Create FinishSession event payload"""
    return VolcengineTTSFunctions.calculate_payload(
      MessageType.FULL_CLIENT_REQUEST,
      EventSend.FinishSession,
      session_id=session_id,
      request_meta={},
    )

  @staticmethod
  def cancel_session_payload(session_id: str) -> bytes:
    """Create CancelSession event payload"""
    return VolcengineTTSFunctions.calculate_payload(
      MessageType.FULL_CLIENT_REQUEST,
      EventSend.CancelSession,
      session_id=session_id,
      request_meta={},
    )

  @staticmethod
  def finish_connection_payload() -> bytes:
    """Create FinishConnection event payload"""
    return VolcengineTTSFunctions.calculate_payload(
      MessageType.FULL_CLIENT_REQUEST, EventSend.FinishConnection
    )

  class SessionFinishedPayload(BaseModel):
    """SessionFinished event payload"""

    status_code: int | None = None
    message: str | None = None

    class Usage(BaseModel):
      text_words: int

    usage: Usage | None = None


class TTS3OutputFormat(BaseModel):
  """TTS 3.0 codecs and their documented rate/bit-rate combinations."""

  format: Literal['mp3', 'pcm', 'ogg_opus'] = 'mp3'
  sample_rate: (
    Literal[8000, 16000, 22050, 24000, 32000, 44100, 48000] | None
  ) = None
  bit_rate: Literal[64000, 160000] | None = None

  @model_validator(mode='after')
  def validate_format(self):
    if self.format == 'ogg_opus' and self.sample_rate not in (None, 48000):
      raise ValueError('TTS 3.0 ogg_opus requires a 48000 Hz sample rate')
    if self.format == 'pcm' and self.bit_rate is not None:
      raise ValueError('TTS 3.0 pcm must omit bit_rate')
    if (
      self.format == 'mp3'
      and self.sample_rate == 8000
      and self.bit_rate not in (None, 64000)
    ):
      raise ValueError('TTS 3.0 8000 Hz mp3 requires a 64000 bps bit rate')
    return self


class TTS3VoiceSettings(BaseModel):
  """Expression controls; voice and language identifiers remain open strings."""

  speed: float = Field(1.0, ge=0.5, le=2.0)
  volume: float = Field(1.0, ge=0.5, le=2.0)
  pitch: int = Field(0, ge=-12, le=12)
  instructions: list[str] = Field(default_factory=list)
  similarity_boost: bool = False
  dialect_boost: bool = False


class TTS3PronunciationDictionary(BaseModel):
  """Pronunciation overrides or text replacements using source/target rules."""

  tone: list[str] = Field(default_factory=list)


class TTS3Watermark(BaseModel):
  """Explicit audio watermark and optional implicit provenance metadata."""

  class AIGCMetadata(BaseModel):
    enable: bool = False
    content_producer: str = ''
    produce_id: str = ''
    content_propagator: str = ''
    propagate_id: str = ''

  aigc_watermark: bool = False
  aigc_metadata: AIGCMetadata | None = None


class TTS3Config(BaseModel):
  """Shared HTTP request and WebSocket init settings from the TTS 3.0 APIs."""

  model_id: str = 'doubao-seed-tts-3.0'
  language_code: str = 'auto'
  output_format: TTS3OutputFormat | None = None
  voice_settings: TTS3VoiceSettings | None = None
  enable_subtitle: bool = False
  pronunciation_dictionary: TTS3PronunciationDictionary | None = None
  session_id: str | None = None
  watermark: TTS3Watermark | None = None
  text_normalization: bool = True
  enable_markdown_filter: bool = False


class TTS3HTTPRequest(TTS3Config):
  """One complete text or SSML input for HTTP streaming synthesis."""

  text: str | None = Field(None, min_length=1, max_length=10000)
  ssml: str | None = Field(None, min_length=1)
  silence_duration: float = Field(0, ge=0, le=30000)

  @model_validator(mode='after')
  def validate_input(self):
    if (self.text is None) == (self.ssml is None):
      raise ValueError('TTS 3.0 requires exactly one of text or ssml')
    return self


class TTS3InitRequest(TTS3Config):
  """First WebSocket text frame, followed by the server's ready event."""

  event: Literal['init'] = 'init'


class TTS3TextRequest(BaseModel):
  """Incremental WebSocket input uses content, not the HTTP text field."""

  event: Literal['text'] = 'text'
  content: str = Field(min_length=1)


class TTS3ControlRequest(BaseModel):
  """Submit a batch, interrupt output, or close the input stream."""

  event: Literal['flush', 'interrupt', 'close']


TTS3Request = Annotated[
  TTS3InitRequest | TTS3TextRequest | TTS3ControlRequest,
  Field(discriminator='event'),
]
_tts3_request_adapter = TypeAdapter(TTS3Request)


class TTS3Error(BaseModel):
  """Error payload shared by HTTP error bodies and WebSocket error events."""

  type: str
  code: str
  message: str
  param: str | None = None
  request_id: str


class TTS3Word(BaseModel):
  """A word's audio alignment in seconds; wire keys use camelCase."""

  model_config = ConfigDict(populate_by_name=True)

  word: str
  start_time: float = Field(alias='startTime')
  end_time: float = Field(alias='endTime')


class TTS3Event(BaseModel):
  """One HTTP JSONL line or WebSocket JSON text frame.

  Phonemes have no documented element schema. Unknown event names and final
  reasons remain strings so consumers can handle provider additions.
  """

  event: str
  session_id: str | None = None
  audio: str | None = None
  text: str | None = None
  words: list[TTS3Word] = Field(default_factory=list)
  phonemes: list[Any] = Field(default_factory=list)
  is_final: bool | None = None
  reason: str | None = None
  error: TTS3Error | None = None

  @property
  def audio_bytes(self) -> bytes:
    """Decode an audio event only when the consumer needs its bytes."""
    return base64.b64decode(self.audio or '', validate=True)

  @property
  def is_session_closed(self) -> bool:
    """A flushed batch may still be followed by audio and alignment events."""
    return (
      self.event == 'final'
      and self.is_final is True
      and self.reason == TTS3FinalReason.closed
    )


def tts3_http_url(voice_id: str) -> str:
  """Encode an account-owned voice ID as one HTTPS URL path segment."""
  if not voice_id:
    raise ValueError('voice_id cannot be empty')
  return (
    f'https://{TTS3_HOST}/api/v3/text-to-speech/'
    f'{quote(voice_id, safe="")}/streaming'
  )


def tts3_websocket_url(voice_id: str) -> str:
  """Encode an account-owned voice ID as one WSS URL path segment."""
  if not voice_id:
    raise ValueError('voice_id cannot be empty')
  return (
    f'wss://{TTS3_HOST}/api/v3/text-to-speech/'
    f'{quote(voice_id, safe="")}/streaming-input'
  )


def encode_tts3_http_request(
  request: dict[str, Any] | TTS3HTTPRequest,
) -> bytes:
  """Encode a validated HTTP JSON body without injecting default options."""
  body = TTS3HTTPRequest.model_validate(request)
  return orjson.dumps(
    body.model_dump(mode='json', exclude_unset=True, exclude_none=True)
  )


def encode_tts3_request(
  event: dict[str, Any]
  | TTS3InitRequest
  | TTS3TextRequest
  | TTS3ControlRequest,
) -> str:
  """Validate and encode one TTS 3.0 WebSocket JSON text frame."""
  request = _tts3_request_adapter.validate_python(event)
  payload = request.model_dump(
    mode='json', exclude_unset=True, exclude_none=True
  )
  payload['event'] = request.event
  return orjson.dumps(payload).decode()


def parse_tts3_event(data: str | bytes | bytearray) -> TTS3Event:
  """Parse one complete JSONL line or one WebSocket text message.

  Split HTTP byte chunks into complete lines before calling this helper.
  Transport buffering, authentication and stream cleanup belong to the caller.
  """
  return TTS3Event.model_validate_json(data)
