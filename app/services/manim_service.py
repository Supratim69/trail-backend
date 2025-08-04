import os
import subprocess
import tempfile
import uuid
import re

MANIM_OUTPUT_DIR = "generated_animations"

def run_manim(code: str, scene_name: str = None) -> str:
    os.makedirs(MANIM_OUTPUT_DIR, exist_ok=True)
    temp_filename = f"manim_scene_{uuid.uuid4().hex}.py"
    temp_filepath = os.path.join(tempfile.gettempdir(), temp_filename)

    with open(temp_filepath, "w") as f:
        f.write(code)
    
    print("Generated code from LLM:\n", code)
    
    if not scene_name:
        scene_name = extract_scene_name(code)

    try:
        cmd = [
            "manim",
            "-pql",
            temp_filepath,
            scene_name,
            "--media_dir", MANIM_OUTPUT_DIR
        ]
        subprocess.run(cmd, check=True)

        # Find the output file recursively
        output_path = find_output_file(MANIM_OUTPUT_DIR, scene_name)
        if not output_path:
            raise RuntimeError("Manim did not produce an output file.")
        return output_path
    finally:
        if os.path.exists(temp_filepath):
            os.remove(temp_filepath)

def extract_scene_name(code: str) -> str:
    match = re.search(r"class\s+(\w+)\s*\(\s*Scene\s*\)", code)
    if match:
        return match.group(1)
    raise ValueError("No Scene class found in the code.")

def find_output_file(base_dir, scene_name):
    """
    Recursively search for the .mp4 file containing the scene name.
    """
    for root, dirs, files in os.walk(base_dir):
        for file in files:
            if file.endswith(".mp4") and scene_name in file:
                return os.path.join(root, file)
    return None