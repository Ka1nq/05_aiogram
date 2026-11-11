from dotenv import load_dotenv
import os

env_path = os.path.join(os.path.dirname(__file__), '.env')
load_dotenv(dotenv_path=env_path)

BOT_TOKEN = os.getenv('BOT_TOKEN')
PROXY_URL = 'socks5://happ-socks:8w5o55Szx4ok@127.0.0.1:10808'