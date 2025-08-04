import os
from app.services.llm_service import prompt_to_code
from app.services.manim_service import run_manim
from app.models.animation_models import AnimationRequest, AnimationResponse
from app.utils.gcs_utils import upload_to_gcs
from app.db import SessionLocal
from app.models.db_models import Animation

def save_animation(prompt, code, gcs_url):
    db = SessionLocal()
    try:
        animation = Animation(prompt=prompt, code=code, gcs_url=gcs_url)
        db.add(animation)
        db.commit()
        db.refresh(animation)
        return animation
    finally:
        db.close()

async def generate_animation(request: AnimationRequest) -> AnimationResponse:
    code = prompt_to_code(request.prompt)
    output_file = run_manim(code)
    bucket_name = os.getenv("GCS_BUCKET_NAME")
    destination_blob_name = f"animations/{os.path.basename(output_file)}"
    public_url = upload_to_gcs(output_file, bucket_name, destination_blob_name)
    animation = save_animation(request.prompt, code, public_url)

    try:
        os.remove(output_file)
    except Exception as e:
        print(f"Warning: Could not delete local file {output_file}: {e}")

    return AnimationResponse(file_url=public_url)