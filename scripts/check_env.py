import os
from dotenv import load_dotenv

load_dotenv()
for k in ["GROQ_API_KEY", "GROQ_PRIMARY_MODEL", "GROQ_FALLBACK_MODEL"]:
    v = os.getenv(k, "")
    print(k, "OK" if v else "MISSING", "len=" + str(len(v)))