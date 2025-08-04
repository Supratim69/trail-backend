from pydantic import BaseModel

class AnimationRequest(BaseModel):
    prompt: str

class AnimationResponse(BaseModel):
    file_url: str