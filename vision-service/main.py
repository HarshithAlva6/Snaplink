from fastapi import FastAPI, UploadFile, File, HTTPException
import google.generativeai as genai
from PIL import Image
import io
import os
import json
from dotenv import load_dotenv

# This line looks for a file named .env and loads its contents into the environment
load_dotenv()

# 1. Initialize our API "Server"
# This 'app' object is the heart of our backend.
app = FastAPI(title="SnapLink Vision Engine")

# 2. Configure the AI (Gemini)
# We use an Environment Variable for the API Key. 
# SECURITY NUGGET: Never hardcode keys! Sony would flag that in a code review immediately.
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    print("WARNING: GEMINI_API_KEY not found. AI features will be disabled.")

# These lines must stay at the 'root' level (unindented) so they run when the server starts.
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-2.0-flash')

# 3. Create the "Interface" for the iPhone App
# @app.post means this endpoint accepts data being SENT to it (like an image).
@app.post("/process-snap")
async def process_snap(file: UploadFile = File(...)):
    """
    This function is the 'Brain' of SnapLink. 
    It takes a screenshot, sends it to Gemini, and returns a 'Note Card' JSON.
    """
    try:
        # Step A: Convert the uploaded file into an Image object Python can understand.
        image_bytes = await file.read()
        img = Image.open(io.BytesIO(image_bytes))

        # Step B: The "Magic" Prompt. 
        # This is where your 'Note interface built on a prompt' requirement lives.
        prompt = """
        Analyze this screenshot for the SnapLink app.
        1. Extract the main subject (Company, Job, or Product).
        2. Create a professional 'Note Card' summary.
        3. Find the official URL (e.g., Careers site or Store).
        
        Return ONLY a JSON object:
        {
            "title": "Naughty Dog Careers",
            "summary": "Full-stack developer role at Sony's premier studio.",
            "action_url": "https://www.naughtydog.com/careers",
            "type": "job"
        }
        """

        # Step C: Ask Gemini to 'see' the image and 'read' our prompt.
        response = model.generate_content([prompt, img])
        
        # Step D: Clean the response and send it back to the phone.
        # Sometimes LLMs add backticks (```json), so we strip them out.
        clean_json = response.text.replace('```json', '').replace('```', '').strip()
        return json.loads(clean_json)

    except Exception as e:
        # If anything goes wrong, we return a 500 error (Server Error).
        raise HTTPException(status_code=500, detail=str(e))

# 4. Success Checker
# A simple way to check if the server is 'awake' from your browser.
@app.get("/health")
def health_check():
    return {"status": "online", "service": "SnapLink Vision Engine"}
