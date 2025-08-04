from fastapi import APIRouter
from app.controllers import animation_controller
from app.models.animation_models import AnimationRequest, AnimationResponse

router = APIRouter()

@router.post("/generate", response_model=AnimationResponse)
async def generate_animation(request: AnimationRequest):
    return await animation_controller.generate_animation(request)