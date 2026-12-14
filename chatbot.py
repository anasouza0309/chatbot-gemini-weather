import os
from google import genai
from google.genai import types

client = genai.Client()

chat = client.chats.create(
    model="gemini-3.5-flash-lite",
    config=types.GenerateContentConfig(
        system_instruction="You are a technical assistant, objective and concise.",
        temperature=0.7
    )
)

print("Chatbot initialized. Type 'exit' to quit.\n")
while True:
    user_input = input("You: ")
    if user_input.strip().lower() in ["exit", "quit"]:
        print("Exiting chat...")
        break

    if not user_input.strip():
        continue

    try:
        response = chat.send_message(user_input)
        print(f"Bot: {response.text}\n")
    except Exception as e:
        print(f"\nError trying to send message: {e}\n")
