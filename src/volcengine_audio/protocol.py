"""Volcengine audio protocol definitions.

This module contains shared protocol definitions used by both TTS and STT services,
including message types, serialization methods, and communication protocols.
"""

import struct
from enum import Enum, IntEnum

HOST = 'openspeech.bytedance.com'
"""Volcengine audio service host"""

TTS3_HOST = 'voice.cn-beijing.volces.com'
"""Host for the TTS 3.0 JSON APIs, distinct from legacy binary services."""

SEEDUPLEX_URL = f'wss://{HOST}/api/v3/duplex/realtime/dialogue'
SEEDUPLEX_DEFAULT_VOICE = 'zh_female_vv_jupiter_bigtts'
SEED_REALTIME_URL = f'wss://{HOST}/api/v3/realtime'


class SeedRealtimeResponseEvent(str, Enum):
  """Response boundaries specific to Seed Realtime 1.0."""

  created = 'response.created'
  canceled = 'response.canceled'
  done = 'response.done'


class SeeduplexServerEventType(str, Enum):
  """Documented native JSON events, separate from binary S2S event IDs."""

  session_created = 'session.created'
  session_updated = 'session.updated'
  session_closed = 'session.closed'
  audio_committed = 'input_audio_buffer.committed'
  transcription_started = 'conversation.item.input_audio_transcription.started'
  transcription_delta = 'conversation.item.input_audio_transcription.delta'
  transcription_completed = (
    'conversation.item.input_audio_transcription.completed'
  )
  transcription_failed = 'conversation.item.input_audio_transcription.failed'
  text_delta = 'response.output_text.delta'
  text_done = 'response.output_text.done'
  audio_started = 'response.output_audio.started'
  audio_delta = 'response.output_audio.delta'
  audio_done = 'response.output_audio.done'
  conversation_added = 'conversation.item.added'
  conversation_retrieved = 'conversation.item.retrieved'
  conversation_deleted = 'conversation.item.deleted'
  function_calls = 'response.function_call_arguments.done'
  done = 'response.done'
  canceled = 'response.canceled'
  error = 'error'


class TTS3ServerEventType(str, Enum):
  """Server events shared by TTS 3.0 HTTP JSONL and WebSocket text frames."""

  ready = 'ready'
  audio = 'audio'
  alignment = 'alignment'
  final = 'final'
  error = 'error'


class TTS3FinalReason(str, Enum):
  """A flushed batch does not close the synthesis session."""

  flushed = 'TTS_STREAM_FINAL_REASON_FLUSHED'
  closed = 'TTS_STREAM_FINAL_REASON_CLOSED'


class ProtocolVersion(Enum):
  """Protocol version for Volcengine audio services"""

  V1 = 0b0001


class HeaderSize(Enum):
  """Header size in 32-bit words"""

  SIZE_4 = 0b0001  # 4 bytes


class MessageType(Enum):
  """Message types for bidirectional communication"""

  FULL_CLIENT_REQUEST = 0b0001
  AUDIO_ONLY_REQUEST = 0b0010
  FULL_SERVER_RESPONSE = 0b1001
  AUDIO_ONLY_RESPONSE = 0b1011
  ERROR_INFORMATION = 0b1111


class MessageTypeSpecificFlag(Enum):
  """Flags for message type specific information"""

  NO_SEQUENCE = 0b0000
  POS_SEQUENCE = 0b0001
  NEG_SEQUENCE = 0b0010
  NEG_WITH_SEQUENCE = 0b0011
  CARRY_EVENT_ID = 0b0100


class SerializationMethod(Enum):
  """Serialization methods for message payloads"""

  RAW = 0b0000
  JSON = 0b0001
  PROTOBUF = 0b0010
  THRFT = 0b0011


class CompressionMethod(Enum):
  """Compression methods for message payloads"""

  NONE = 0b0000
  GZIP = 0b0001


class AudioCodec(Enum):
  """Audio codec types"""

  raw = 'raw'
  opus = 'opus'  # for ogg


class AsrMessageType(Enum):
  """Message types specific to ASR (speech recognition)"""

  FULL_CLIENT_REQUEST = 0b0001
  AUDIO_ONLY_REQUEST = 0b0010
  FULL_SERVER_RESPONSE = 0b1001
  SERVER_ACK = 0b1011
  SERVER_ERROR_RESPONSE = 0b1111


class AsrMessageTypeSpecificFlag(Enum):
  """Flags specific to ASR message types"""

  # requests
  # full client request or non-last audio only request
  NO_SEQUENCE = 0b0000
  POS_SEQUENCE = 0b0001
  # last audio only request without sequence
  NEG_SEQUENCE = 0b0010
  # last audio only request with sequence
  NEG_WITH_SEQUENCE = 0b0011
  # responses
  # full client response or non-last audio only response
  NEG_SEQUENCE_1 = 0b0011


class EventSend(IntEnum):
  """Events sent from client to server"""

  StartConnection = 1
  FinishConnection = 2
  StartSession = 100
  CancelSession = 101
  FinishSession = 102
  TaskRequest = 200
  UpdateConfig = 201
  SayHello = 300
  EndASR = 400
  ChatTTSText = 500
  ChatTextQuery = 501
  ChatRAGText = 502
  ConversationCreate = 510
  ConversationUpdate = 511
  ConversationRetrieve = 512
  ConversationTruncate = 513
  ConversationDelete = 514
  ClientInterrupt = 515


class EventReceive(IntEnum):
  """Events received from server"""

  ConnectionStarted = 50
  ConnectionFailed = 51
  ConnectionFinished = 52
  SessionStarted = 150
  SessionCanceled = 151
  SessionFinished = 152
  SessionFailed = 153
  USAGE = 154
  ConfigUpdated = 251
  TTSSentenceStart = 350
  TTSSentenceEnd = 351
  TTSResponse = 352
  TTSSubtitle = 364
  TTSEnded = 359
  ASRInfo = 450
  ASRResponse = 451
  ASREnded = 459
  ChatResponse = 550
  ChatTextQueryConfirmed = 553
  ChatEnded = 559
  ConversationCreated = 567
  ConversationUpdated = 568
  ConversationRetrieved = 569
  ConversationTruncated = 570
  ConversationDeleted = 571
  DialogCommonError = 599
  SESSION_ALREADY_FINISHED = 45000000
  INVALID_MODEL = 45000001
  REQUESTED_RESOURCE_NOT_GRANTED = 45000030
  WAITING_NEXT_PACKET_TIMEOUT = 45000081
  # TODO(Deo): need to check what this code is, in tts
  UNKNOWN = 50000000
  # TODO(Deo): need to check what this code is, in dialogue
  UNKNOWN1 = 55000000
  SERVER_PROCESSING_ERROR = 55000001
  SERVICE_UNAVAILABLE = 55000030
  AUDIO_FLOW_ERROR = 55002070


def generate_header(
  message_type: MessageType = MessageType.FULL_CLIENT_REQUEST,
  message_type_specific_flags: MessageTypeSpecificFlag = MessageTypeSpecificFlag.NO_SEQUENCE,
  serial_method: SerializationMethod = SerializationMethod.JSON,
  compression_type: CompressionMethod = CompressionMethod.NONE,
  reserved_data: int = 0x00,
) -> bytearray:
  """Generate protocol header for Volcengine audio services.

  Args:
      message_type: Type of message being sent
      message_type_specific_flags: Specific flags for the message type
      serial_method: Serialization method for payload
      compression_type: Compression method for payload
      reserved_data: Reserved byte (default 0x00)

  Returns:
      4-byte header as bytearray

  Header structure:
      - Byte 0: protocol_version(4 bits), header_size(4 bits)
      - Byte 1: message_type(4 bits), message_type_specific_flags(4 bits)
      - Byte 2: serialization_method(4 bits), message_compression(4 bits)
      - Byte 3: reserved(8 bits)
  """
  header = bytearray()
  header_size = 1
  header.append((ProtocolVersion.V1.value << 4) | header_size)
  header.append((message_type.value << 4) | message_type_specific_flags.value)
  header.append((serial_method.value << 4) | compression_type.value)
  header.append(reserved_data)
  return header


def generate_before_payload(sequence: int) -> bytearray:
  """Generate sequence number before payload.

  Args:
      sequence: Sequence number (signed 32-bit integer)

  Returns:
      4-byte sequence as bytearray
  """
  before_payload = bytearray()
  before_payload.extend(struct.pack('>i', sequence))
  return before_payload
