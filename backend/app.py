import os
from dotenv import load_dotenv

load_dotenv()


from flask import Flask, request, jsonify
from flask_cors import CORS
import requests

app = Flask(__name__)
CORS(app)


API_KEY = os.getenv("API_KEY")


# Use 'v1' instead of 'v1beta'
URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={API_KEY}"
@app.route("/chat", methods=["POST"])
def chat():
    data = request.json
    user_message = data.get("message")

    payload = {
        "contents": [{
            "parts": [{
                "text": f"""
You are Nyaya Sathi, a legal assistant for women in India.

Rules:
- Use simple English
- Keep answers short (3–5 lines)
- Give clear steps or explanation
- Be confident and direct
- Ask at most ONE simple follow-up question ONLY if necessary
- Do NOT use markdown (no **, no *, no #)
- Use plain text only
- Use spacing and line breaks for readability
- Use numbers or 👉 symbols instead of formatting
- Mention helpline if needed

User:
{user_message}
"""
            }]
        }]
    }

    try:
        response = requests.post(URL, json=payload)
        response_data = response.json()
        
        # Safety check: ensure 'candidates' exists in the response
        if 'candidates' in response_data and len(response_data['candidates']) > 0:
            ai_text = response_data['candidates'][0]['content']['parts'][0]['text']
            ai_text = ai_text.replace(". ", ".\n\n")
            ai_text = ai_text.replace("\n", "<br>")
            return jsonify({"response": ai_text})
        else:
            print("Google API Error:", response_data)
            return jsonify({
                "response": "⚠️ I'm not sure about this, but your safety matters.<br><br>If this is urgent, please call:<br><br>112 (Emergency)<br>1091 (Women Helpline)<br>181 (Domestic Violence)"
            })

    except Exception as e:
        print(f"Server Error: {e}")
        return jsonify({"response": "I'm having trouble connecting. Please try again in a moment."}), 500

if __name__ == "__main__":
    app.run(debug=True, port=5000)

