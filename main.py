# Serve static files and handle forms
from fastapi import FastAPI, Form
from fastapi.responses import Response, FileResponse
from fastapi.staticfiles import StaticFiles
#import google.generativeai as genai
from google import genai
from fastapi import FastAPI, Form
from fastapi.responses import Response, FileResponse
# import google.generativeai as genai
from google import genai
from google.genai import types
import os
import base64
from openai import OpenAI

from dotenv import load_dotenv
load_dotenv()

app = FastAPI()

# Mount a static files route at /static so frontend can load images like tree.png
app.mount("/static", StaticFiles(directory="./static"), name="static")

# Load your Gemini/GenAI API key from the environment for safety.
# Set in zsh: export GENAI_API_KEY="your_api_key_here"
api_key = os.environ.get("GENAI_API_KEY")
openai_api_key = os.environ.get("OPENAI_API_KEY")
if not api_key:
    raise RuntimeError(
        "GENAI_API_KEY environment variable not set.\n"
        "Set it with: export GENAI_API_KEY=\"your_api_key_here\""
    )
if not openai_api_key:
    raise RuntimeError(
        "OPENAI_API_KEY environment variable not set.\n"
        "Set it with: export OPENAI_API_KEY=\"your_api_key_here\""
    )

client = genai.Client(api_key=api_key)

@app.get("/")
async def root():
    """Serve the project's `index.html` at the root path."""
    return FileResponse("index.html")


@app.get("/favicon.ico")
async def favicon():
    """Serve `favicon.ico` if present, otherwise return 204."""
    if os.path.exists("favicon.ico"):
        return FileResponse("favicon.ico")
    return Response(status_code=204)


@app.post("/generate")
async def generate_image(prompt: str = Form(...)):
    """Generate an image from the given prompt and return raw image bytes.

    The client expects a binary image response (e.g. PNG). `size` should be
    like "32x32" or "64x64" and will be passed to the image generation API.
    """
    prompt = f'a 3D pixel art of a {prompt}. transparent background' if prompt else 'a small 3D pixel art of a random item that could be a Christmas present. transparent background'
    
    print(f"Received prompt: {prompt}")

    try:
        response = client.models.generate_images(
            model="imagen-4.0-generate-001",
            prompt=prompt,
            config=types.GenerateImagesConfig(
                number_of_images=1,
            ),
        )
        image_bytes = response.generated_images[0].image.image_bytes
    except Exception as e:
        print(f"Error generating image using imagen-4.0-generate-001: Use a cheap model instead. Exception: {e}")
        client = OpenAI(api_key=openai_api_key)
        response = client.images.generate(
            model="gpt-image-1",
            prompt=prompt,
            size='1024x1024',
            n=1,
        )

        image_base64 = response.data[0].b64_json
        image_bytes = base64.b64decode(image_base64)

    return Response(content=image_bytes, media_type="image/png")