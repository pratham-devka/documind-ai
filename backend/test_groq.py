from groq import Groq

import config

if not config.GROQ_API_KEY:
    raise SystemExit("ERROR: GROQ_API_KEY is missing in backend/.env")
if not config.GROQ_MODEL:
    raise SystemExit("ERROR: GROQ_MODEL is missing in backend/.env")

client = Groq(api_key=config.GROQ_API_KEY)

try:
    response = client.chat.completions.create(
        model=config.GROQ_MODEL,
        messages=[{"role": "user", "content": "Reply with exactly: DocuMind is ready"}],
        max_tokens=500,
    )
    print("Groq says:", response.choices[0].message.content)
except Exception as e:
    print("Groq call failed ->", type(e).__name__, ":", e)