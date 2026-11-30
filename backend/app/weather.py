import httpx

from .language import words


def weather_reply(city, locale):
    def local(en, ml, hi):
        return words(locale, en, ml, hi)

    if not city:
        return local(
            "Sure. Which city should I check?",
            "ശരി. ഏത് നഗരത്തിലെ കാലാവസ്ഥ നോക്കണം?",
            "ज़रूर। किस शहर का मौसम देखूँ?",
        )
    try:
        name, _, region = city.partition(",")
        region = region.strip().casefold()
        with httpx.Client(timeout=5) as client:
            places = (
                client.get(
                    "https://geocoding-api.open-meteo.com/v1/search",
                    params={"name": name.strip(), "count": 8, "language": "en"},
                )
                .raise_for_status()
                .json()
            )
            results = places.get("results", [])
            if region:
                results = [
                    place
                    for place in results
                    if region
                    in " ".join(
                        (place.get(field) or "")
                        for field in ("admin1", "admin2", "country")
                    ).casefold()
                ]
            if not results:
                return local(
                    f"I couldn't find {city}. Can you give me the nearest city?",
                    f"{city} കണ്ടെത്താനായില്ല. അടുത്തുള്ള നഗരം പറയാമോ?",
                    f"मुझे {city} नहीं मिला। नज़दीकी शहर बता सकते हैं?",
                )
            distinct = {
                (place.get("admin1") or place["name"], place.get("country", ""))
                for place in results
                if place["name"].casefold() == name.strip().casefold()
                and (place.get("population") or 0) >= 50000
            }
            if not region and len(distinct) > 1:
                locations = " / ".join(
                    ", ".join(filter(None, place)) for place in sorted(distinct)[:3]
                )
                return local(
                    f"Which {name} do you mean? Please say the city and region. {locations}.",
                    f"ഏത് {name}? നഗരവും പ്രദേശവും പറയാമോ? {locations}.",
                    f"कौन सा {name}? शहर और राज्य बताइए। {locations}।",
                )
            place = results[0]
            conditions = (
                client.get(
                    "https://api.open-meteo.com/v1/forecast",
                    params={
                        "latitude": place["latitude"],
                        "longitude": place["longitude"],
                        "current": "temperature_2m",
                        "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max",
                        "timezone": "auto",
                        "forecast_days": 1,
                    },
                )
                .raise_for_status()
                .json()
            )
        name = ", ".join(
            v for v in (place["name"], place.get("admin1"), place.get("country")) if v
        )
        reading = round(conditions["current"]["temperature_2m"])
        day = conditions["daily"]
        low, high = (
            round(day["temperature_2m_min"][0]),
            round(day["temperature_2m_max"][0]),
        )
        rain = day["precipitation_probability_max"][0]
        first = local(
            f"It's {reading}°C in {name}. Today should be around {low}–{high}°C.",
            f"{name} ഇപ്പോൾ {reading}°C ആണ്. ഇന്ന് {low}–{high}°C പ്രതീക്ഷിക്കാം.",
            f"{name} में अभी {reading}°C है। आज {low}–{high}°C रहने का अनुमान है।",
        )
        return (
            first
            if rain is None
            else first
            + " "
            + local(
                f"The highest chance of precipitation today is {rain}%.",
                f"ഇന്നത്തെ ഏറ്റവും ഉയർന്ന മഴസാധ്യത {rain}% ആണ്.",
                f"आज बारिश की अधिकतम संभावना {rain}% है।",
            )
        )
    except (httpx.HTTPError, KeyError, TypeError, ValueError, IndexError):
        return local(
            "I can't reach the weather service right now. Try again in a moment.",
            "ഇപ്പോൾ കാലാവസ്ഥാ സേവനം ലഭ്യമല്ല. അൽപ്പസമയത്തിന് ശേഷം വീണ്ടും ശ്രമിക്കൂ.",
            "मौसम सेवा अभी उपलब्ध नहीं है। थोड़ी देर बाद फिर कोशिश करें।",
        )
