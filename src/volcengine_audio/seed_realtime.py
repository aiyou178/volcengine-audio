"""Native JSON frames for Doubao Seed Realtime 1.0."""

from typing import Annotated, Any, Literal

import orjson
from pydantic import BaseModel, Field, NonNegativeInt, TypeAdapter

from .protocol import SeedRealtimeResponseEvent, SeeduplexServerEventType
from .realtime import (
  SeeduplexAudioRequest,
  SeeduplexControlRequest,
  SeeduplexConversationCreateRequest,
  SeeduplexConversationDeleteRequest,
  SeeduplexConversationRetrieveRequest,
  SeeduplexConversationUpdateRequest,
  SeeduplexExtension,
  SeeduplexSpeechRequest,
  _RealtimeEvent,
  _RealtimeSession,
  _SeeduplexRequest,
)


class SeedRealtimeVideo(BaseModel):
  frame_format: Literal['PNG', 'JPEG']
  frame_rate: Literal[2, '2'] = 2


class SeedRealtimeSession(_RealtimeSession):
  model: Literal['1.3.0.0'] = '1.3.0.0'
  video: SeedRealtimeVideo | None = None


class SeedRealtimeSessionRequest(_SeeduplexRequest):
  type: Literal['session.create', 'session.update']
  session: SeedRealtimeSession
  extension: SeeduplexExtension | None = None


class SeedRealtimeImageRequest(_SeeduplexRequest):
  type: Literal['input_image_buffer.append'] = 'input_image_buffer.append'
  image: str
  frame_id: str = ''


SeedRealtimeRequest = Annotated[
  SeedRealtimeSessionRequest
  | SeedRealtimeImageRequest
  | SeeduplexControlRequest
  | SeeduplexAudioRequest
  | SeeduplexSpeechRequest
  | SeeduplexConversationCreateRequest
  | SeeduplexConversationUpdateRequest
  | SeeduplexConversationRetrieveRequest
  | SeeduplexConversationDeleteRequest,
  Field(discriminator='type'),
]
_request = TypeAdapter(SeedRealtimeRequest)


def encode_seed_realtime_request(
  event: dict[str, Any] | _SeeduplexRequest,
) -> str:
  """Validate a 1.3 request and preserve explicitly supplied wire fields."""
  request = _request.validate_python(event)
  payload = request.model_dump(mode='json', by_alias=True, exclude_unset=True)
  payload['type'] = request.type
  if isinstance(request, SeedRealtimeSessionRequest):
    payload['session']['model'] = request.session.model
  return orjson.dumps(payload).decode()


class SeedRealtimeTokenDetails(BaseModel):
  text_tokens: NonNegativeInt = 0
  audio_tokens: NonNegativeInt = 0
  image_tokens: NonNegativeInt = 0


class SeedRealtimeInputTokens(SeedRealtimeTokenDetails):
  cached_tokens: NonNegativeInt = 0
  cached_tokens_details: SeedRealtimeTokenDetails | None = None


class SeedRealtimeDuration(BaseModel):
  vision_duration_ms: NonNegativeInt = 0
  audio_duration_ms: NonNegativeInt = 0


class SeedRealtimeUsage(BaseModel):
  total_tokens: NonNegativeInt = 0
  input_tokens: NonNegativeInt = 0
  output_tokens: NonNegativeInt = 0
  input_token_details: SeedRealtimeInputTokens | None = None
  output_token_details: SeedRealtimeTokenDetails | None = None
  duration_details: SeedRealtimeDuration | None = None


class SeedRealtimeResponse(BaseModel):
  id: str = ''
  usage: SeedRealtimeUsage | None = None


class SeedRealtimeEvent(_RealtimeEvent):
  """Downstream envelope, including the response lifecycle and usage."""

  type: SeedRealtimeResponseEvent | SeeduplexServerEventType | str
  session: SeedRealtimeSession = Field(default_factory=SeedRealtimeSession)
  response: SeedRealtimeResponse | None = None


def parse_seed_realtime_event(frame: str | bytes) -> SeedRealtimeEvent:
  return SeedRealtimeEvent.model_validate_json(frame)
