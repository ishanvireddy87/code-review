import os
import time
from dotenv import load_dotenv
from hindsight_client import Hindsight

load_dotenv()
key = os.getenv("HINDSIGHT_API_KEY")
print("Key loaded:", bool(key))

c = Hindsight(base_url="https://api.hindsight.vectorize.io", api_key=key)
bank = "reviewmemory-check"

c.retain(
    bank_id=bank,
    content="The team's reviewer REJECTED a comment about formatting. Reason: we run black in CI.",
)
print("Retained. Waiting for Hindsight to index it...")
time.sleep(5)

print("RECALL:", c.recall(bank_id=bank, query="What does this team reject in code review?"))
print("REFLECT:", c.reflect(bank_id=bank, query="Should a review agent comment on formatting for this team? Why?"))