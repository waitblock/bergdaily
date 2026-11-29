from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

import streamlit as st
from requests import RequestException
import string


DIET_CODE_COLORS = {"VGT": "orange", "VGN": "green", "HAL": "blue"}


@st.cache_data(ttl=900, show_spinner="Loading menu...")
def load_menu():
    from fetch import fetch_meals

    return fetch_meals()


def parse_serve_date(recipe):
    value = (recipe.get("Serve_Date") or recipe["serve_date"]).strip()
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).date()
    except ValueError:
        return datetime.strptime(value.split()[0], "%m/%d/%Y").date()


def render_menu():
    today = datetime.now(ZoneInfo("America/New_York")).date()
    day_options = {
        "Today": today,
        "Tomorrow": today + timedelta(days=1),
        "In 2 days": today + timedelta(days=2),
    }
    selected_day = st.segmented_control(
        "Menu date",
        list(day_options),
        default="Today",
        required=True,
        wrap=False,
        key="menu_date",
        persist_state="session",
    )
    day = day_options[selected_day]
    st.caption(f"{day.strftime("%A, %B")} {day.day}")

    try:
        recipes = load_menu()
    except (RequestException, KeyError, ValueError):
        st.error("Could not load the Annenberg menu. Try again in a moment.")
        return

    meals = {meal: {} for meal in ("Breakfast", "Lunch", "Dinner", "Brain Break")}
    excluded_categories = ["salad bar", "whole grain pasta bar"]
    excluded_items = {
        "butterscotch topping",
        "caramel dessert sauce",
        "hot fudge",
        "maraschino cherry halves",
        "plain m&m topping",
        "rainbow sprinkles",
        "whipped topping",
    }

    for recipe in recipes:
        if parse_serve_date(recipe) != day:
            continue

        name = recipe["Recipe_Print_As_Name"]
        if " ".join(name.split()).casefold() in excluded_items:
            continue

        category = " ".join((recipe.get("Menu_Category_Name") or "").split()) or "Other"
        category = string.capwords(category.replace(" /", "/").replace("/ ", "/"))
        if category.casefold() in excluded_categories:
            continue
        if category.casefold() == "veg,vegan":
            category = "Vegetarian/Vegan"
        if category.casefold() == "sand/deli":
            category = "Sandwich/Deli"
        if category.casefold() == "brain break":
            meal = "Brain Break"
            category = "Brain Break"
        else:
            meal = " ".join(recipe["Meal_Name"].split()).title().removesuffix(" Menu")

        if meal in meals:
            dish_key = (recipe.get("Recipe_Number"), name)

            # Insert while preventing duplicate recipes
            meals[meal].setdefault(category, {}).setdefault(dish_key, recipe)

    # Automatically select tab based on current time
    local_time = datetime.now(ZoneInfo("America/New_York")).time()

    if local_time < time(10, 30):
        default_meal = "Breakfast"
    elif local_time < time(14, 30):
        default_meal = "Lunch"
    elif local_time < time(19, 30):
        default_meal = "Dinner"
    else:
        default_meal = "Brain Break"

    meal_tabs = st.tabs(list(meals), default=default_meal, key="menu_meal_tabs")
    for tab, categories in zip(meal_tabs, meals.values()):
        with tab:
            if not categories:
                st.caption("No items listed for this meal.")

            for category, dishes in categories.items():
                if category != "Brain Break":
                    st.subheader(category)
                for index, recipe in enumerate(dishes.values()):
                    column_index = index % 2
                    if column_index == 0:
                        columns = st.columns(2, gap="xsmall", wrap=False)
                    with columns[column_index].container(border=True, gap="xxsmall", height="stretch"):
                        st.markdown(f"**{recipe['Recipe_Print_As_Name']}**")

                        details = []
                        calories = recipe.get("Calories")
                        if calories is not None and str(calories).strip():
                            details.append(f"{calories} calories")
                        serving_size = (recipe.get("Serving_Size") or "").strip().lower()
                        if serving_size:
                            details.append(f"({serving_size})")
                        if details:
                            st.caption(" ".join(details))

                        codes = recipe.get("Recipe_Web_Codes") or []
                        unique_codes = dict.fromkeys(code.strip().upper() for code in codes if code.strip())
                        if unique_codes:
                            badges = [f":{DIET_CODE_COLORS.get(code, 'gray')}-badge[{code}]" for code in unique_codes]
                            st.markdown(" ".join(badges))


if __name__ == "__main__":
    from app import render_header

    render_header()
    render_menu()
