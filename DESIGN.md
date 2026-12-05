**Overview**

My project has four main files:
- `app.py`: Serves as the entry point for the program. It manages high-level functions, such as page switching (the `/` and `/chat` routes in `main()`) and data caching for the menu information (in `load_menu()`) by calling functions from `fetch.py`, `menu.py`, and `chat.py`.
- `fetch.py`: Handles data fetching from the HUDS API (`fetch_meals()` requests `/ats/dining/v3/recipes`) and provides functions for parsing (including `parse_recipe()`) so it's easier to use in other parts of the program.
- `menu.py`: Provides the UI to display the menu (in `render_menu()`) and filter out meals. The dietary and allergen filters are applied by `matches_menu_filters()`.
- `chat.py`: Provides the UI to talk with the chatbot (in `render_chat()`) and interfaces with the chatbot API (in `complete_chat()`) to generate responses to user questions.

**Key Design Decisions**
1. I chose to use Streamlit over Flask as my web framework, because it provided many of the UI elements that I was looking for (such as the chatbot UI), meaning that I could spend more time on other aspects of the project instead of trying to create my own UI from scratch using HTML and CSS. However, this did mean that I was pretty much stuck with the UI structure provided by Streamlit.
2. I organized my code into the four files as mentioned above in the overview to keep each function of the app separate and in its own file, making it easier to work on and diagnose problems in a specific component of the app. The app has three main components, each of which has their own file: the menu display (`menu.py`), the chatbot (`chat.py`), and the interface between my program and the HUDS API (`fetch.py`). The fourth file, `app.py` is what actually ties all of these separate components together.
3. One tricky decision I made was about what meals to actually display to users. Ultimately, after playing around a bit, I decided that the best way was to display everything, except meals that were available in Annenberg on all three days in the data, as students likely were already aware of those items being served. In `fetch_meals()` in `fetch.py`, `recipe_day_counts` counts each `Recipe_Number` once per day, and the `new_only` option keeps recipes that appear on at most two days. This does mean that some meals that are regularly served in Annenberg may not appear in the app, even if students would otherwise find them useful to know about. However, I felt this was a worthwhile trade-off, as my goal with the app was to highlight meals that were less predictable or might otherwise go unnoticed, rather than simply reproduce the dining hall's entire menu. This approach also made the information presented in the app more concise and easier for students to navigate.

**One Challenge**

One problem that I had was that when I tried opening the website on my phone, the prompt box was hidden, and the user had to scroll down to find it, which isn't very good usability wise. After messing with the size of the chat history container, I realized that the reason for this issue was that I had used a fixed height for the chat history box, which did look fine on my laptop. However, on smaller screens, the chat history container was too large, causing the prompt box to go off the screen.

To fix this issue, I used a small JavaScript component (`watch_chat_height` in `chat.py`) to continuously measure the space available in the browser window and dynamically change the size of the chat history container (the `chat_history` container in `render_chat()`) so that when the prompt box was placed under the chat history container, it would always be in view at the bottom of the page when the page loads or is resized.

**Looking Back**

If I could start over, I’d spend more time exploring Harvard Dining’s API before building the interface. I’d look at several days of menus to see which dishes repeat and how consistently the API reports ingredients, allergens, and nutrition. That would help me decide earlier what the app should show and what questions the chatbot could reliably answer.

If I had more time, I’d add photos of meals served at Annenberg so students could see what they look like before heading to the dining hall. I’d also add optional accounts so students could save their favorite dishes and dietary filters across devices and sign up for email notifications when one of their favorite meals on the menu.

**AI Disclosure**

I used PyCharm with the Codex integration for this project. I mainly used Codex to write features, find bugs, and explain how to use libraries/APIs I was unfamiliar with (e.g. Streamlit and Groq).

One representative example of my AI use is when I was creating the UI for the menu (`render_menu()` in `menu.py`). I asked it to use Streamlit elements and create a UI to display what meals were on the menu for each meal. I got back a usable interface, but it was a little clunky and some of the buttons were unintuitive, so I went back and made small tweaks to the date selector and meal selector to make it look more streamlined and easy to use. I also changed the generated UI to ensure that the website remained mobile-friendly by ensuring that the cards containing information about each meal would scale correctly.

Another representative example of my AI use is when I asked the AI to generate a function to provide context to the chatbot from the menu API data (`menu_chat_context()` in `chat.py`). The function I got back was pretty good, but it didn't include some information I thought was pretty important, so I modified the function to include those details in the context passed to the chatbot. The context groups dishes by date and meal and includes each dish’s name, dietary labels, and reported allergens.

The menu UI and tool calling functionality for the chatbot (`render_menu()` in `menu.py` and `get_recipe_details()` in `chat.py`, respectively) are substantially AI generated, but I did go back and make changes to improve usability and fix errors.