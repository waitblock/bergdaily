# BergDaily

by Ethan Xu

BergDaily is a dining app for first-years that allows users to view what's new on the menu each day in Annenberg Hall, and ask questions about the menu to a chatbot.

**Github:** https://github.com/waitblock/bergdaily

**Video:** https://youtu.be/kM-uf7eTPH8

**Requirements/Setup:**
- Python 3.14 (or compatible)
- Install dependencies with `pip install -r requirements.txt`

**Configuration:**

Step 0: Create a `.env` file in the root folder of the project

Step 1: Obtain HUIT Dining API Key
- Visit https://portal.apis.huit.harvard.edu/ and log in
- Click the dropdown with your email, then click 'Apps'
- Click '+ new app'
- Fill out the information, and in the section that says 'APIs', type in 'dining' into the 'Filter APIs:' field and click 'Enable' on 'Dining API' when it comes up
- The status will change to 'Save to enable'
- Hit the blue 'Save' button
- You'll see a new section that says 'API Keys'
- Copy the displayed string under 'Key' (not 'Secret') and paste it into the `.env` file like so: `DINING_API_KEY=YOUR_KEY_HERE`, replacing `YOUR_KEY_HERE` with the key from the HUIT website

Step 2: Obtain Groq API Key
- Visit https://console.groq.com/home and create a new account
- Once you're logged in, click on `API Keys` in the navbar
- Then click '+ Create API Key' to create a new API key
- Copy the key displayed on the website into the `.env` file like so: `GROQ_API_KEY=YOUR_KEY_HERE`, replacing `YOUR_KEY_HERE` with the key from the HUIT website

When you're done, your `.env` file should look like this:

```
DINING_API_KEY=YOUR_KEY_HERE
GROQ_API_KEY=YOUR_KEY_HERE
```

**Running:**
- Type `streamlit run app.py`
- The app should automatically open on http://localhost:8501, but if it doesn't, just open it manually in the browser

**Using:**
- You can change between the different days to see what's being served later in the week
- You can also change between the different meals (Breakfast, Lunch, etc.)
- Click on filters to filter out dishes based on allergies and dietary restrictions (you can also choose to display information about carbs in the filter menu)
- If you click on the sidebar and switch to chat, you can ask the chatbot questions about the meals and the menu