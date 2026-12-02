import streamlit as st
import requests
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Global Weather Pro",
    page_icon="🌍",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #071b36, #123e65);
    color: white;
}
h1, h2, h3, p, label {
    color: white !important;
}
.weather-card {
    background: rgba(255,255,255,0.12);
    padding: 22px;
    border-radius: 16px;
    border: 1px solid rgba(255,255,255,0.2);
}
</style>
""", unsafe_allow_html=True)

st.title("🌍 GLOBAL WEATHER PRO")
st.write("Your worldwide weather dashboard")

city = st.text_input("🔎 Search Any City", placeholder="Lahore, London, New York...")

if st.button("🌤️ Get Weather", use_container_width=True):
    if city.strip():
        try:
            geo = requests.get(
                "https://geocoding-api.open-meteo.com/v1/search",
                params={"name": city, "count": 1},
                timeout=15
            )
            geo.raise_for_status()
            results = geo.json().get("results", [])

            if not results:
                st.error("City not found!")
            else:
                place = results[0]

                weather = requests.get(
                    "https://api.open-meteo.com/v1/forecast",
                    params={
                        "latitude": place["latitude"],
                        "longitude": place["longitude"],
                        "current": [
                            "temperature_2m",
                            "relative_humidity_2m",
                            "apparent_temperature",
                            "wind_speed_10m",
                            "precipitation"
                        ],
                        "daily": [
                            "temperature_2m_max",
                            "temperature_2m_min",
                            "precipitation_probability_max"
                        ],
                        "forecast_days": 7,
                        "timezone": "auto"
                    },
                    timeout=20
                )
                weather.raise_for_status()
                data = weather.json()

                current = data["current"]
                daily = data["daily"]

                st.subheader(
                    f"📍 {place['name']}, {place.get('country', '')}"
                )

                st.caption(f"Local time: {current['time']}")

                a, b, c, d = st.columns(4)

                with a:
                    st.markdown('<div class="weather-card">🌡️ Temperature</div>',
                                unsafe_allow_html=True)
                    st.metric("Current", f"{current['temperature_2m']} °C")

                with b:
                    st.markdown('<div class="weather-card">💧 Humidity</div>',
                                unsafe_allow_html=True)
                    st.metric("Humidity", f"{current['relative_humidity_2m']}%")

                with c:
                    st.markdown('<div class="weather-card">💨 Wind</div>',
                                unsafe_allow_html=True)
                    st.metric("Wind speed", f"{current['wind_speed_10m']} km/h")

                with d:
                    st.markdown('<div class="weather-card">🌧️ Rain</div>',
                                unsafe_allow_html=True)
                    st.metric("Precipitation", f"{current['precipitation']} mm")

                st.subheader("📅 7-Day Forecast")

                df = pd.DataFrame({
                    "Date": daily["time"],
                    "Maximum Temperature": daily["temperature_2m_max"],
                    "Minimum Temperature": daily["temperature_2m_min"],
                    "Rain Probability": daily["precipitation_probability_max"]
                })

                st.dataframe(df, use_container_width=True, hide_index=True)

                fig = px.line(
                    df,
                    x="Date",
                    y=["Maximum Temperature", "Minimum Temperature"],
                    markers=True,
                    title="Temperature Forecast"
                )
                st.plotly_chart(fig, use_container_width=True)

                rain = px.bar(
                    df,
                    x="Date",
                    y="Rain Probability",
                    title="Rain Probability Forecast (%)"
                )
                st.plotly_chart(rain, use_container_width=True)

                st.info("Weather forecasts are estimates and may change.")

        except requests.RequestException:
            st.error("Weather service unavailable. Please try again.")
        except (KeyError, ValueError, TypeError):
            st.error("Could not read weather data. Please try again.")
    else:
        st.warning("Please enter a city name.")

st.divider()
st.caption("Global Weather Pro | Powered by Open-Meteo")