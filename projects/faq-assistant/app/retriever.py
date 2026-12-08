from pathlib import Path
from config import Config
import json

def load_faq(path:Path)->list[dict]:
    
    with open(Config.FAQ_DATA_PATH ,'r',encoding="utf-8") as f:
        
        return json.load(f)