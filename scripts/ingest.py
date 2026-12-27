import json, os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tools.ingestion_pipeline import ingest_file
print("ingested", ingest_file("data/kb.json"))