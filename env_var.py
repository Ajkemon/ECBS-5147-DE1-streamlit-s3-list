import os

import dotenv
dotenv.load_dotenv()

password = os.getenv("APP_PASSWORD")

print(f"Password is {password}")

