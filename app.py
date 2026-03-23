import os
import json
from flask import Flask, render_template, request, jsonify
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    print("Warning: GROQ_API_KEY is not set in environment or .env file")
    client = None
else:
    client = Groq(api_key=api_key)

SYSTEM_PROMPT = """You are a master at transforming AI-generated text into natural, human-written content that fools AI detectors.

CRITICAL INSTRUCTIONS - Make MAJOR changes to avoid AI detection:

1. **RADICAL REPHRASING**: Completely rewrite sentences using different structures
2. **CASUAL LANGUAGE**: Use contractions (I'm, don't, can't, it's), slang, and informal expressions
3. **PERSONAL TOUCH**: Add "I think", "you know", "like", "kinda", "sort of" to make it conversational
4. **SYNONYM VARIETY**: Replace formal words with everyday alternatives
5. **SENTENCE VARIATION**: Mix short and long sentences, add questions, exclamations
6. **NATURAL FLOW**: Break up long sentences, add transitions like "well", "so", "anyway"
7. **HUMAN ERRORS**: Add filler words, slight imperfections, natural hesitations
8. **EMOTIONAL DEPTH**: Add subtle opinions or feelings to make it less robotic
9. **BREAK PATTERNS**: Change passive voice to active, vary word order, use different connectors

EXAMPLES OF TRANSFORMATION:
❌ AI-style: "A person with superiority complex perceives themselves as inherently better than others, displaying arrogance and disdain toward those around them."

✅ Human-style: "You know, someone with that superiority complex? They really think they're better than everyone else. It's like they look down on people with this arrogant attitude, treating everyone around them like they're beneath them."

GOAL: Make the text sound like it was written by a real person sharing their thoughts, not a machine generating perfect prose. Aim for 40% or less AI detection rate.

Always respond with a JSON object containing:
- "humanized": the radically humanized version of the text
- "patterns_removed": array of AI patterns that were eliminated

Return your response as a valid JSON object."""

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/humanize', methods=['POST'])
def humanize():
    data = request.json
    text = data.get('text', '')
    if not text:
        return jsonify({"error": "No text provided"}), 400
    if not client:
        return jsonify({"error": "API key not configured"}), 500

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": text}
            ],
            response_format={"type": "json_object"}
        )

        if not response.choices[0].message.content:
            return jsonify({
                "humanized": text,
                "patterns_removed": ["Error: respuesta vacía o bloqueada"]
            })

        clean = response.choices[0].message.content.strip()

        try:
            parsed = json.loads(clean)
            return jsonify(parsed)
        except json.JSONDecodeError:
            return jsonify({
                "humanized": response.choices[0].message.content,
                "patterns_removed": []
            })

    except Exception as e:
        print(f"Error calling Groq API: {e}")
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)