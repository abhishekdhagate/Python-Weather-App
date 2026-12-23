import tkinter as tk
from tkinter import messagebox
import requests


def get_condition(code):
    if code == 0:
        return "Sunny", "☀️"
    elif code in [1, 2, 3]:
        return "Cloudy", "☁️"
    elif code in [45, 48]:
        return "Foggy", "🌫️"
    elif code in [51, 53, 55, 56, 57]:
        return "Drizzle", "🌦️"
    elif code in [61, 63, 65, 66, 67, 80, 81, 82]:
        return "Rainy", "🌧️"
    elif code in [71, 73, 75, 77, 85, 86]:
        return "Snowy", "❄️"
    elif code in [95, 96, 99]:
        return "Thunderstorm", "⛈️"
    else:
        return "Clear", "🌤️"


def get_card_colors(code):
    if code == 0:
        return "#FFF1B8", "#654900"
    elif code in [1, 2, 3]:
        return "#DCEBFA", "#18324D"
    elif code in [45, 48]:
        return "#E5E7EB", "#374151"
    elif code in [51, 53, 55, 56, 57]:
        return "#D7F0F7", "#164E63"
    elif code in [61, 63, 65, 66, 67, 80, 81, 82]:
        return "#C7DDF5", "#15345B"
    elif code in [71, 73, 75, 77, 85, 86]:
        return "#EAF4FF", "#23415F"
    elif code in [95, 96, 99]:
        return "#E7D9F7", "#43236B"
    else:
        return "#E0E7FF", "#263568"


def get_weather():
    city = city_entry.get().strip()

    if not city:
        messagebox.showwarning("Warning", "Enter city name")
        return

    search_button.config(state="disabled", text="LOADING...")

    try:
        geo_url = (
            f"https://geocoding-api.open-meteo.com/v1/search?"
            f"name={city}&count=1&language=en&format=json"
        )

        geo_response = requests.get(geo_url, timeout=10)
        geo_response.raise_for_status()
        geo_data = geo_response.json()

        if not geo_data.get("results"):
            messagebox.showerror("Error", "City not found!")
            return

        place = geo_data["results"][0]
        lat = place["latitude"]
        lon = place["longitude"]

        weather_url = (
            f"https://api.open-meteo.com/v1/forecast?"
            f"latitude={lat}&longitude={lon}"
            f"&current=temperature_2m,relative_humidity_2m,"
            f"apparent_temperature,wind_speed_10m,weather_code"
            f"&daily=temperature_2m_max,temperature_2m_min,weather_code"
            f"&forecast_days=5"
        )

        weather_response = requests.get(weather_url, timeout=10)
        weather_response.raise_for_status()
        weather_data = weather_response.json()

        current = weather_data["current"]
        daily = weather_data["daily"]

        # Current Weather
        code = current["weather_code"]
        condition, emoji = get_condition(code)

        city_label.config(
            text=f"{place['name']}, {place.get('country', '')}"
        )

        icon_label.config(text=emoji)

        temp_label.config(
            text=f"{current['temperature_2m']}°C"
        )

        condition_label.config(text=condition)

        humidity_label.config(
            text=f"Humidity\n{current['relative_humidity_2m']}%"
        )

        wind_label.config(
            text=f"Wind Speed\n{current['wind_speed_10m']} km/h"
        )

        feels_label.config(
            text=f"Feels Like\n{current['apparent_temperature']}°C"
        )

        # Remove Previous Forecast Cards
        for widget in forecast_cards_frame.winfo_children():
            widget.destroy()

        # Create New Forecast Cards
        for i in range(len(daily["time"])):

            date = daily["time"][i]
            max_temp = daily["temperature_2m_max"][i]
            min_temp = daily["temperature_2m_min"][i]
            weather_code = daily["weather_code"][i]

            day_condition, day_icon = get_condition(weather_code)
            card_bg, card_fg = get_card_colors(weather_code)

            # Individual Forecast Card
            card = tk.Frame(
                forecast_cards_frame,
                bg=card_bg,
                padx=10,
                pady=10,
                highlightthickness=1,
                highlightbackground="#FFFFFF"
            )
            card.pack(fill="x", pady=6)

            # Day and Icon
            day_title = tk.Label(
                card,
                text=f"{day_icon}  DAY {i + 1}",
                font=("Arial", 13, "bold"),
                bg=card_bg,
                fg=card_fg
            )
            day_title.pack(anchor="w")

            # Date
            date_label = tk.Label(
                card,
                text=date,
                font=("Arial", 10),
                bg=card_bg,
                fg=card_fg
            )
            date_label.pack(anchor="w", pady=3)

            # Condition
            condition_day_label = tk.Label(
                card,
                text=day_condition,
                font=("Arial", 11, "bold"),
                bg=card_bg,
                fg=card_fg
            )
            condition_day_label.pack(anchor="w", pady=3)

            # Max and Min Temperature
            temp_frame = tk.Frame(card, bg=card_bg)
            temp_frame.pack(fill="x", pady=4)

            max_label = tk.Label(
                temp_frame,
                text=f"🌡 Max: {max_temp}°C",
                font=("Arial", 10, "bold"),
                bg=card_bg,
                fg=card_fg
            )
            max_label.pack(side="left", expand=True, anchor="w")

            min_label = tk.Label(
                temp_frame,
                text=f"❄ Min: {min_temp}°C",
                font=("Arial", 10, "bold"),
                bg=card_bg,
                fg=card_fg
            )
            min_label.pack(side="left", expand=True, anchor="w")

        # Update Forecast Scroll
        forecast_canvas.update_idletasks()

        forecast_canvas.configure(
            scrollregion=forecast_canvas.bbox("all")
        )

        forecast_canvas.yview_moveto(0)

    except requests.exceptions.RequestException as e:
        messagebox.showerror("Network Error", str(e))

    except Exception as e:
        messagebox.showerror("Error", str(e))

    finally:
        search_button.config(state="normal", text="SEARCH")


# Main Window
root = tk.Tk()
root.title("Professional Live Weather App")
root.geometry("850x650")
root.minsize(650, 500)
root.configure(bg="#101D36")


# Heading
title = tk.Label(
    root,
    text="WEATHER APP",
    font=("Arial", 25, "bold"),
    bg="#101D36",
    fg="white"
)
title.pack(pady=15)


# Search Section
search_frame = tk.Frame(root, bg="#101D36")
search_frame.pack(pady=8)

city_entry = tk.Entry(
    search_frame,
    font=("Arial", 17),
    justify="center",
    width=22
)
city_entry.pack(side="left", padx=8)

search_button = tk.Button(
    search_frame,
    text="SEARCH",
    font=("Arial", 12, "bold"),
    bg="#00B4D8",
    fg="white",
    command=get_weather,
    padx=15,
    pady=7
)
search_button.pack(side="left")


# Main Content Area
content_frame = tk.Frame(root, bg="#101D36")
content_frame.pack(
    fill="both",
    expand=True,
    padx=15,
    pady=10
)


# LEFT SIDE - Current Weather
left_frame = tk.Frame(content_frame, bg="#101D36")
left_frame.pack(
    side="left",
    fill="both",
    expand=True
)


city_label = tk.Label(
    left_frame,
    text="Search Your City",
    font=("Arial", 18, "bold"),
    bg="#101D36",
    fg="white"
)
city_label.pack(pady=10)


icon_label = tk.Label(
    left_frame,
    text="🌤️",
    font=("Arial", 55),
    bg="#101D36",
    fg="white"
)
icon_label.pack()


temp_label = tk.Label(
    left_frame,
    text="--°C",
    font=("Arial", 42, "bold"),
    bg="#101D36",
    fg="white"
)
temp_label.pack()


condition_label = tk.Label(
    left_frame,
    text="Weather Condition",
    font=("Arial", 16),
    bg="#101D36",
    fg="#90E0EF"
)
condition_label.pack(pady=8)


# Weather Information
info_frame = tk.Frame(left_frame, bg="#1D3557")
info_frame.pack(
    fill="x",
    padx=5,
    pady=15
)


humidity_label = tk.Label(
    info_frame,
    text="Humidity\n--%",
    font=("Arial", 11, "bold"),
    bg="#1D3557",
    fg="white",
    pady=15
)
humidity_label.pack(side="left", expand=True)


wind_label = tk.Label(
    info_frame,
    text="Wind Speed\n-- km/h",
    font=("Arial", 11, "bold"),
    bg="#1D3557",
    fg="white",
    pady=15
)
wind_label.pack(side="left", expand=True)


feels_label = tk.Label(
    info_frame,
    text="Feels Like\n--°C",
    font=("Arial", 11, "bold"),
    bg="#1D3557",
    fg="white",
    pady=15
)
feels_label.pack(side="left", expand=True)


# RIGHT SIDE - 5 Day Forecast
right_frame = tk.Frame(
    content_frame,
    bg="#1D3557",
    width=300
)
right_frame.pack(
    side="right",
    fill="both",
    padx=10
)
right_frame.pack_propagate(False)


forecast_title = tk.Label(
    right_frame,
    text="5-DAY FORECAST",
    font=("Arial", 16, "bold"),
    bg="#1D3557",
    fg="#90E0EF"
)
forecast_title.pack(pady=15)


# Forecast Scroll Container
forecast_container = tk.Frame(
    right_frame,
    bg="#1D3557"
)
forecast_container.pack(
    fill="both",
    expand=True,
    padx=10,
    pady=5
)


forecast_canvas = tk.Canvas(
    forecast_container,
    bg="#1D3557",
    highlightthickness=0
)
forecast_canvas.pack(
    side="left",
    fill="both",
    expand=True
)


forecast_scrollbar = tk.Scrollbar(
    forecast_container,
    orient="vertical",
    command=forecast_canvas.yview
)
forecast_scrollbar.pack(
    side="right",
    fill="y"
)


forecast_canvas.configure(
    yscrollcommand=forecast_scrollbar.set
)


# Frame inside Canvas
forecast_cards_frame = tk.Frame(
    forecast_canvas,
    bg="#1D3557"
)

forecast_window = forecast_canvas.create_window(
    (5, 5),
    window=forecast_cards_frame,
    anchor="nw"
)


def resize_forecast(event):
    forecast_canvas.itemconfig(
        forecast_window,
        width=event.width - 10
    )


forecast_canvas.bind(
    "<Configure>",
    resize_forecast
)


def update_forecast_scroll(event):
    forecast_canvas.configure(
        scrollregion=forecast_canvas.bbox("all")
    )


forecast_cards_frame.bind(
    "<Configure>",
    update_forecast_scroll
)


def forecast_mousewheel(event):
    forecast_canvas.yview_scroll(
        int(-1 * (event.delta / 120)),
        "units"
    )


forecast_canvas.bind_all(
    "<MouseWheel>",
    forecast_mousewheel
)


# Initial Message
initial_label = tk.Label(
    forecast_cards_frame,
    text="Search a city\nto see forecast",
    font=("Arial", 11),
    bg="#1D3557",
    fg="white",
    pady=15
)
initial_label.pack(fill="x")


# Footer
footer = tk.Label(
    root,
    text="Powered by Open-Meteo",
    font=("Arial", 10),
    bg="#101D36",
    fg="#90E0EF"
)
footer.pack(pady=5)


root.mainloop()