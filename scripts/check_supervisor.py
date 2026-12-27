import os, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.getcwd())
from dotenv import load_dotenv
load_dotenv()

from orchestration.router import ModelRouter

r = ModelRouter()
msgs = [{"role": "system", "content": "Route the query. Reply with JSON only, in this exact shape: {\"next_agent\": \"product\"|\"customer\"|\"followup\"|\"FINISH\", \"reason\": \"...\"}."},
        {"role": "user", "content": "What is the refund policy?"}]
print(r.structured(msgs))