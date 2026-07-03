from app.agents.weather_agent import weather_agent

weather = weather_agent.get_weather(
    latitude=28.6139,
    longitude=77.2090
)

print(weather)