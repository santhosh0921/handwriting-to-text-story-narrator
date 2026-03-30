import os
from flask import Flask, render_template, request, redirect, url_for, send_from_directory
from werkzeug.utils import secure_filename
from PIL import Image
import easyocr
import torch
from transformers import pipeline
import pyttsx3
import tempfile

# Configuration
UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "bmp", "tiff"}

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Ensure upload folder exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialize EasyOCR reader (CPU by default). Language 'en' for English handwriting.
# Note: Creating the reader will download some weights on first run.
reader = easyocr.Reader(["en"], gpu=False)  # set gpu=True if you have CUDA

# Initialize a transformers text-generation / summarization pipeline.
# We'll use a compact model to expand/clean text into a short narrated story.
# You can change the model name to another (e.g., "facebook/bart-large-cnn" for summarization).
story_pipeline = pipeline("text2text-generation", model="google/flan-t5-small", device=-1)

# Initialize pyttsx3 for offline TTS
tts_engine = pyttsx3.init()
tts_engine.setProperty("rate", 160)  # speech rate


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def ocr_image_to_text(image_path):
    """
    Uses EasyOCR to read text from the image.
    Returns a plain string (concatenated lines).
    """
    # EasyOCR returns list of (bbox, text, confidence)
    results = reader.readtext(image_path)
    lines = [res[1] for res in results]
    # join with spaces or newlines — we'll use newline to reflect lines
    text = "\n".join(lines)
    return text


def nlp_generate_story(raw_text):
    """
    Simple NLP step: given raw OCR text (often messy),
    we create a prompt to ask the model to clean up and write a short narrated story.
    """
    prompt = (
        "You are a creative storyteller. Clean up the following raw handwritten text and "
        "turn it into a short, engaging story in narrative voice. Keep it to 3-6 sentences.\n\n"
        f"Raw text:\n{raw_text}\n\nStory:"
    )
    # Use text2text-generation pipeline. Adjust max_length as needed.
    out = story_pipeline(prompt, max_length=200, do_sample=True, top_p=0.9, num_return_sequences=1)
    story = out[0]["generated_text"] if isinstance(out, list) else str(out)
    return story.strip()


def text_to_speech_to_file(text):
    """
    Use pyttsx3 to speak text and save to a temporary WAV file.
    pyttsx3 does not provide built-in saving across all platforms; as a workaround,
    we can run it to say the text while recording to a temp file using pyttsx3's save_to_file
    (supported), then run engine.runAndWait().
    """
    # Use a temp file
    tmp_fd, tmp_path = tempfile.mkstemp(suffix=".mp3")
    os.close(tmp_fd)

    # pyttsx3 supports save_to_file in many engines (sapi5/nsss)
    try:
        tts_engine.save_to_file(text, tmp_path)
        tts_engine.runAndWait()
    except Exception as e:
        # fallback: try to speak without saving, and return None
        print("TTS save failed:", e)
        try:
            tts_engine.say(text)
            tts_engine.runAndWait()
            return None
        except Exception as e2:
            print("TTS speak failed:", e2)
            return None

    return tmp_path


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        # Check file
        if "handwriting" not in request.files:
            return redirect(request.url)
        file = request.files["handwriting"]
        if file.filename == "":
            return redirect(request.url)
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            saved_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            file.save(saved_path)

            # OCR
            raw_text = ocr_image_to_text(saved_path)

            # NLP -> Story
            story = nlp_generate_story(raw_text)

            # TTS -> file
            audio_path = text_to_speech_to_file(story)
            audio_filename = None
            if audio_path:
                audio_filename = os.path.basename(audio_path)
                # move audio into uploads to serve to browser
                dest = os.path.join(app.config["UPLOAD_FOLDER"], audio_filename)
                try:
                    os.replace(audio_path, dest)
                except Exception:
                    # if replace fails, try copy
                    import shutil
                    shutil.copy(audio_path, dest)

            return render_template("result.html", raw_text=raw_text, story=story, audio_filename=audio_filename, image_filename=filename)

    return render_template("index.html")


@app.route("/uploads/<path:filename>")
def uploaded_file(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename, as_attachment=False)


if __name__ == "__main__":
    # Using flask built-in server for demo. For production, use gunicorn/uWSGI.
    app.run(host="127.0.0.1", port=5000, debug=True)
