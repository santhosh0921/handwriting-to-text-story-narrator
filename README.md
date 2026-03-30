# ✍️ AI Handwriting to Story Generator

## 🚀 Overview

This project is an AI-powered web application that converts handwritten text from images into meaningful stories and generates audio narration.

It uses Optical Character Recognition (OCR) to extract text, Natural Language Processing (NLP) to transform it into a story, and Text-to-Speech (TTS) to generate voice output.

---

## ✨ Features

* 🖼️ Upload handwritten image (PNG, JPG, JPEG, BMP, TIFF)
* 🔍 Extract text using EasyOCR
* 🧠 Convert raw text into a short story using NLP (Transformers)
* 🔊 Generate audio narration (Text-to-Speech)
* 📄 Display extracted text, generated story, and audio output

---

## 🛠️ Tech Stack

### Backend:

* Python
* Flask

### AI / ML:

* EasyOCR (Text Recognition)
* Hugging Face Transformers (FLAN-T5)
* PyTorch

### Audio:

* pyttsx3 (Offline Text-to-Speech)

### Other:

* PIL (Image Processing)

---

## ⚙️ How It Works

1. User uploads a handwritten image
2. EasyOCR extracts text from the image
3. NLP model cleans and converts text into a story
4. TTS engine converts story into speech
5. Output is displayed with audio playback

---

## 📂 Project Structure

/app.py → Main Flask application
/templates → HTML files
/uploads → Uploaded images & audio files

---

## 🚀 How to Run Locally

### 1️⃣ Clone Repository

```bash id="l4l7v1"
git clone https://github.com/yourusername/ai-handwriting-story-generator.git
cd ai-handwriting-story-generator
```

### 2️⃣ Install Dependencies

```bash id="1h9h9c"
pip install -r requirements.txt
```

### 3️⃣ Run Application

```bash id="tf8cm0"
python app.py
```

### 4️⃣ Open in Browser

```
http://127.0.0.1:5000
```

---

## 📸 Screenshots

(Add UI screenshots here)

---

## 🎯 Future Improvements

* Support multiple languages
* Improve handwriting accuracy
* Add user authentication
* Deploy using Docker / Cloud
* Replace TTS with advanced voice models

---

## ⚠️ Notes

* First run may take time (model download)
* Works best with clear handwriting images

---

## 👩‍💻 Author

s santhosh kumar

MCA Final Year | MERN & AI Developer

---

## ⭐ Support

If you like this project, give it a ⭐ on GitHub!
