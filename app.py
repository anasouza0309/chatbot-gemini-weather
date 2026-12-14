import requests
import streamlit as st
from google import genai
from google.genai import types

# Function to get the current weather for a given city using the Open-Meteo API
def get_weather(city: str) -> str:
    try:
       geo_url = f"https://open-meteo.com{city}&count=1&language=pt"
       geo_response = requests.get(geo_url, timeout=5).json()

       if not geo_response.get("results"):
        return f"It was not possible to find the weather for this city.'{city}'"
        
       location = geo_response["results"][0]
       lat, lon = location["latitude"], location["longitude"]
       name = f"{location['name']}, {location.get('admin1', '')}"

       weather_url = f"https://open-meteo.com?latitude={lat}&longitude={lon}&current_weather=true"
       weather_response = requests.get(weather_url, timeout=5).json()

       current_weather = weather_response.get("current_weather")
       if not current_weather:
           return f"It was not possible to find the weather for this city.'{city}'"

       temperature = current_weather.get("temperature")
       windspeed = current_weather.get("windspeed")
       return f"The current temperature in {name} is {temperature}°C with a windspeed of {windspeed} m/s."
    except Exception as e:
       return f"An error occurred while fetching the weather: {e}"

# Streamlit app to display the weather for a given city
st.set_page_config(page_title="Weather App", page_icon="🌤️")
st.title("Chatbot with weather forecast")

if "chat" not in st.session_state:
    client = genai.Client()
    st.session_state.chat = client.chats.create(
        model="gemini-3.5-flash-lite",
        config=types.GenerateContentConfig(
            system_instruction="You are a utility assistant, when asked, provide the current weather for a given city.",
            tools=[get_weather],
            temperature=0.7
        )
    )
    st.session_state.mensagens = []

    for msg in st.session_state.mensagens:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])


if prompt := st.chat_input("Type your message or ask for the weather..."):
    st.session_state.mensagens.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                response = st.session_state.chat.send_message(prompt)
                st.markdown(response.text)
                st.session_state.mensagens.append({"role": "assistant", "content": response.text})
            except Exception as e:
                st.error(f"Communication error: {e}")


