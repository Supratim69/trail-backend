from dotenv import load_dotenv
load_dotenv()

import os
import requests
import re

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-pro:generateContent"

class GeminiAPIError(Exception):
    pass

def prompt_to_code(prompt: str) -> str:
    """
    Sends a prompt to Gemini 2.5 Pro and returns the extracted Manim code.
    Raises GeminiAPIError with a user-friendly message on failure.
    """
    if not GEMINI_API_KEY:
        raise GeminiAPIError("Gemini API key is not set. Please check your environment variables.")

    system_prompt = (
        "You are an expert Python developer. "
        "Given a user prompt, generate a minimal Manim Scene class that animates the request. "
        "Always use this template:\n\n"
        "from manim import *\n\n"
        "class MyScene(Scene):\n"
        "    def construct(self):\n"
        "        # Your animation code here\n\n"
        "Replace 'MyScene' with a descriptive class name based on the animation. "
        "Always inherit from 'Scene' (not ThreeDScene or any other base class). "
        "Only use color constants defined in Manim, such as RED, BLUE, GREEN, YELLOW, WHITE, BLACK, ORANGE, PURPLE, PINK, TEAL, GOLD, MAROON, etc. "
        "If you need brown, use '#8B4513' or another hex code as the color. "
        "Only use rate functions from the rate_functions module, e.g. rate_func=rate_functions.bounce. "
        "If you use a rate function, always prefix it with rate_functions. "
        "Only return the code, inside triple backticks.\n\n"
        "For example, if the user prompt is 'Animate a red circle moving right', output:\n"
        "```python\n"
        "from manim import *\n\n"
        "class RedCircleMoveRight(Scene):\n"
        "    def construct(self):\n"
        "        circle = Circle(color=RED)\n"
        "        self.play(circle.animate.shift(RIGHT * 3))\n"
        "```\n"
    )

    data = {
        "contents": [
            {"role": "user", "parts": [{"text": system_prompt}]},
            {"role": "user", "parts": [{"text": prompt}]}
        ]
    }

    headers = {"Content-Type": "application/json"}
    params = {"key": GEMINI_API_KEY}

    try:
        response = requests.post(
            GEMINI_API_URL,
            headers=headers,
            params=params,
            json=data,
            timeout=120
        )
        response.raise_for_status()
    except requests.exceptions.Timeout:
        raise GeminiAPIError("Gemini API timed out. Please try again or increase the timeout.")
    except requests.exceptions.RequestException as e:
        raise GeminiAPIError(f"Network error while contacting Gemini API: {e}")

    try:
        resp_json = response.json()
        candidates = resp_json.get("candidates")
        if not candidates:
            raise GeminiAPIError("Gemini API returned no candidates. Response: " + str(resp_json))
        content = candidates[0]["content"]["parts"][0].get("text", "")
    except Exception as e:
        raise GeminiAPIError(f"Failed to parse Gemini response: {e}\nRaw response: {response.text}")

    code = extract_code_from_response(content)
    if not code or "class" not in code or "Scene" not in code:
        raise GeminiAPIError(
            "Gemini did not return a valid Manim Scene class. "
            "Please try rephrasing your prompt or check the system prompt for correctness."
        )
    return code

def extract_code_from_response(response_content: str) -> str:
    """
    Extracts Python code from a markdown code block in the LLM response.
    """
    match = re.search(r"```(?:python)?\n(.*?)```", response_content, re.DOTALL)
    if match:
        return match.group(1).strip()
    return response_content.strip()  # fallback