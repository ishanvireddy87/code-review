import os
from dotenv import load_dotenv
from hindsight_client import Hindsight

load_dotenv()
c = Hindsight(base_url="https://api.hindsight.vectorize.io", api_key=os.getenv("HINDSIGHT_API_KEY"))
c.retain(bank_id="test", content="The team rejected formatting comments.")
print(c.recall(bank_id="test", query="what does the team reject?"))