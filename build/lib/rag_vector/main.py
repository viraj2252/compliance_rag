import os
from dotenv import load_dotenv

def main():
    load_dotenv()
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key:
        print("OpenAI API key loaded successfully.")
    else:
        print("Could not find OpenAI API key.")

if __name__ == "__main__":
    main()
