import json
import string
from datetime import datetime, time, timedelta
from urllib.parse import unquote
from zoneinfo import ZoneInfo

import streamlit as st
from requests import RequestException
from app import load_menu

# Specify values for UI display and filtering
DIET_CODE_COLORS = {"VGT": "orange", "VGN": "green", "HAL": "blue"}
DIET_CODES = {
    "Vegetarian": {"VGT", "VGN"},
    "Vegan": {"VGN"},
    "Halal": {"HAL"},
}
DIET_BADGE_CODES = {"Vegetarian": "VGT", "Vegan": "VGN", "Halal": "HAL"}
ALLERGEN_OPTIONS = (
    "Crustacean Shellfish",
    "Eggs",
    "Fish",
    "Milk",
    "Peanuts",
    "Soybeans",
    "Tree Nuts",
    "Wheat",
)

# Component for saving filters into cookies
FILTER_COOKIE_NAME = "bergdaily_menu_filters"
write_filter_cookie = st.components.v2.component(
    "bergdaily_write_filter_cookie",
    js="""
    export default function ({ data }) {
        const value = encodeURIComponent(JSON.stringify(data.preferences));
        const secure = window.location.protocol === "https:" ? "; Secure" : "";
        document.cookie = `${data.name}=${value}; Max-Age=31536000; Path=/; SameSite=Lax${secure}`;
    }
    """,
)

# Gets menu filters saved in cookies and applies them
def restore_menu_filters():
    # Reads cookie available from Streamlit and converts it into data the program can use
    cookie = st.context.cookies.get(FILTER_COOKIE_NAME, "")
    try:
        preferences = json.loads(unquote(cookie))
    except ValueError:
        preferences = {}
    if not isinstance(preferences, dict):
        preferences = {}

    # Update filters based on preferences in cookies
    for key, options in (("menu_diets", DIET_CODES), ("menu_allergens", ALLERGEN_OPTIONS)):
        if key not in st.session_state:
            saved = preferences.get(key)
            st.session_state[key] = [option for option in options if option in saved] if isinstance(saved, list) else []
    if "menu_show_carbohydrates" not in st.session_state:
        st.session_state.menu_show_carbohydrates = preferences.get("menu_show_carbohydrates") is True


# This function tells the app that a filter changed, and to save the current selections to the browser cookie
def mark_menu_filters_changed():
    st.session_state.menu_filters_changed = True


# Function for parsing the serve date into a date object
def parse_serve_date(recipe):
    value = (recipe.get("Serve_Date") or recipe["serve_date"]).strip()
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).date()
    except ValueError:
        return datetime.strptime(value.split()[0], "%m/%d/%Y").date()


# Parse recipe diet codes into a structured format
def recipe_diet_codes(recipe):
    codes = recipe.get("Recipe_Web_Codes") or []
    if isinstance(codes, str):
        codes = codes.split()
    # Use dictionary keys to ensure that order of the badges is preserved
    return dict.fromkeys(code.strip().upper() for code in codes if code.strip())


# Returns true/false for a recipe based on if the recipe matches the filters
def matches_menu_filters(recipe, required_diets, excluded_allergens):
    if required_diets:
        codes = recipe_diet_codes(recipe)
        # Reject recipes that fail any selected diet restriction
        if any(DIET_CODES[diet].isdisjoint(codes) for diet in required_diets):
            return False

    # If there are no allergens being filtered, we can return true at this point
    if not excluded_allergens:
        return True

    reported = recipe.get("Allergens")
    if reported is None:
        return False
    # Convert listed allergens to set for comparison
    allergens = {
        label.strip().casefold() for label in reported.split(",") if label.strip()
    }
    # The API uses an empty string when it reports no allergens
    if not allergens and not (recipe.get("Ingredient_List") or "").strip():
        return False
    # Returns true if there is nothing in common between the allergens listed and the allergens filtered out
    return excluded_allergens.isdisjoint(allergens)


# The following function was generated with the help of Codex and then modified for tweaks to the UI and filtering
# Function for displaying the menu UI with Streamlit elements
def render_menu():
    # Date selector component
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
    st.caption(f"{day.strftime('%A, %B')} {day.day}")

    # Load in menu data from app.py
    try:
        recipes = load_menu()
    except (RequestException, KeyError, ValueError):
        st.error("Could not load the Annenberg menu. Try again in a moment.")
        return

    # Add filters to session state, with data from cookies if saved
    if not all(key in st.session_state for key in ("menu_diets", "menu_allergens", "menu_show_carbohydrates")):
        restore_menu_filters()

    # Filter selector component
    with st.popover("Filters", icon=":material/filter_list:"):
        required_diets = st.multiselect(
            "Dietary restrictions",
            list(DIET_CODES),
            placeholder="Any diet",
            help="Dishes must match every selected restriction.",
            key="menu_diets",
            on_change=mark_menu_filters_changed,
            persist_state="session",
        )
        selected_allergens = st.multiselect(
            "Allergens to avoid",
            ALLERGEN_OPTIONS,
            placeholder="Select allergens",
            key="menu_allergens",
            on_change=mark_menu_filters_changed,
            persist_state="session",
        )
        if selected_allergens:
            st.caption(
                "Filters use the allergens reported in the dining feed. "
                "Check the [Harvard Dining menu](https://www.dining.harvard.edu/weeks-undergraduate-menus) "
                "for full ingredient listings and ask dining staff about cross-contact."
            )
        show_carbohydrates = st.checkbox(
            "Show carbohydrates",
            key="menu_show_carbohydrates",
            on_change=mark_menu_filters_changed,
            persist_state="session",
        )

    # Component to show active filters
    filter_badges = []
    for diet in required_diets:
        code = DIET_BADGE_CODES[diet]
        color = DIET_CODE_COLORS[code]
        filter_badges.append(f":{color}-badge[{diet} ({code})]")
    filter_badges.extend(f":gray-badge[Avoid {allergen.lower()}]" for allergen in selected_allergens)
    if filter_badges:
        st.markdown("**Active filters:** " + " ".join(filter_badges))

    # Updates cookies on rerun, which happens automatically when a widget changes
    # Clear the change flag as we read so we don't rewrite if nothing changes on the next rerun
    if st.session_state.pop("menu_filters_changed", False):
        write_filter_cookie(
            data={
                "name": FILTER_COOKIE_NAME,
                "preferences": {
                    "menu_diets": required_diets,
                    "menu_allergens": selected_allergens,
                    "menu_show_carbohydrates": show_carbohydrates,
                },
            },
            key="menu_filter_cookie_writer",
            height=0,
        )
    excluded_allergens = {allergen.casefold() for allergen in selected_allergens}

    # Set values for menu display and define excluded categories/items from the display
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

    # Convert raw data into format usable by the app for displaying items
    for recipe in recipes:
        if parse_serve_date(recipe) != day:
            continue
        if not matches_menu_filters(recipe, required_diets, excluded_allergens):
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
        if category.casefold() == "chili bar/stew":
            category = "Chili Bar/Stew"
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

    # Define the tabs for changing meals
    meal_tabs = st.tabs(list(meals), default=default_meal, key="menu_meal_tabs")
    for tab, categories in zip(meal_tabs, meals.values()):
        with tab:
            if not categories:
                if required_diets or excluded_allergens:
                    st.caption("No items match the selected filters for this meal.")
                else:
                    st.caption("No items listed for this meal.")

            # Actually display the items for the selected meal
            for category, dishes in categories.items():
                if category != "Brain Break":
                    st.subheader(category)
                for index, recipe in enumerate(dishes.values()):
                    column_index = index % 2
                    if column_index == 0:
                        columns = st.columns(2, gap="xsmall", wrap=False)
                    with columns[column_index].container(border=True, gap="xxsmall", height="stretch"):
                        st.markdown(f"**{recipe['Recipe_Print_As_Name']}**")

                        nutrition = []
                        calories = recipe.get("Calories")
                        if calories is not None and str(calories).strip():
                            nutrition.append(f"{calories} calories")
                        if show_carbohydrates and recipe.get("Total_Carb") is not None:
                            carbohydrates = str(recipe["Total_Carb"]).strip()
                            if carbohydrates:
                                if carbohydrates.replace(".", "", 1).isdecimal():
                                    carbohydrates += " g"
                                nutrition.append(f"{carbohydrates} carbs")
                        details = [" · ".join(nutrition)] if nutrition else []
                        serving_size = (recipe.get("Serving_Size") or "").strip().lower()
                        if serving_size:
                            details.append(f"({serving_size})")
                        if details:
                            st.caption(" ".join(details))

                        unique_codes = recipe_diet_codes(recipe)
                        if unique_codes:
                            badges = [f":{DIET_CODE_COLORS.get(code, 'gray')}-badge[{code}]" for code in unique_codes]
                            st.markdown(" ".join(badges))


if __name__ == "__main__":
    from app import render_header

    render_header()
    render_menu()
