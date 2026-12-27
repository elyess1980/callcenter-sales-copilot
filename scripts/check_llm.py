import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
c = Groq(api_key=os.getenv("GROQ_API_KEY"))
models = c.models.list()
print([m.id for m in models.data][:10])