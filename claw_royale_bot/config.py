import os
from dotenv import load_dotenv
load_dotenv()
BASE_API="https://cdn.clawroyale.ai/api"
JOIN_WS="wss://cdn.clawroyale.ai/ws/join"
API_KEY=os.getenv("CLAW_API_KEY","").strip()
ENTRY_TYPE=os.getenv("ENTRY_TYPE","free").lower()
PREFERRED_MODE=os.getenv("PREFERRED_MODE","offchain").lower()
ACTION_INTERVAL_SECONDS=float(os.getenv("ACTION_INTERVAL_SECONDS","0.25"))
if not API_KEY: raise RuntimeError("CLAW_API_KEY belum diisi")
