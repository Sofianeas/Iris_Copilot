# verifier_cle_gemini.py -- a la racine du projet
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
cle = os.getenv("GEMINI_API_KEY")

if not cle:
    print("❌ GEMINI_API_KEY absente ou vide dans .env")
else:
    try:
        client = genai.Client(api_key=cle)
        reponse = client.models.generate_content(model="gemini-2.5-flash", contents="dis juste 'ok'")
        print("✅ Clé valide, réponse Gemini :", reponse.text)
    except Exception as exc:
        print("❌ Clé invalide ou problème réseau :", repr(exc))