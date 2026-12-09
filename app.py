
import streamlit as st

try:
    import ollama
except ImportError:
    ollama = None

import json
import time
import re
from datetime import datetime
import pandas as pd

# =========================================================
# 1. WEBSITE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Fairlane Coffee House",
    page_icon="☕",
    layout="wide"
)

OWNER_USERNAME = "Grace"
OWNER_PASSWORD = "ISM580"
OLLAMA_MODEL = "llama3.2"

# =========================================================
# 2. OLLAMA AI CONNECTION
# =========================================================

def ask_ollama(prompt, system_instruction=""):
    """Send a prompt to Ollama when available."""

    if ollama is None:
        return (
            "The AI Barista is temporarily unavailable because "
            "the Ollama package is not installed on the server. "
            "Please try again later."
        )

    try:
        messages = []

        if system_instruction:
            messages.append({
                "role": "system",
                "content": system_instruction
            })

        messages.append({
            "role": "user",
            "content": prompt
        })

        response = ollama.chat(
            model=OLLAMA_MODEL,
            messages=messages,
            options={"temperature": 0.7}
        )

        return response["message"]["content"].strip()

    except Exception as error:
        return (
            "The AI assistant is temporarily unavailable. "
            "Please try again later."
        )


# =========================================================
# 3. PRODUCT MENU
# =========================================================

# Format: name, category, description, price

menu_items = [
    # HOT COFFEE
    ("Vanilla Latte", "Hot Coffee", "Espresso, steamed milk and sweet vanilla.", 4.75),
    ("Cappuccino", "Hot Coffee", "Rich espresso with creamy milk foam.", 4.25),
    ("Caramel Macchiato", "Hot Coffee", "Espresso, steamed milk and caramel.", 5.25),
    ("Caffè Americano", "Hot Coffee", "Espresso blended with hot water.", 3.50),
    ("Caffè Mocha", "Hot Coffee", "Espresso, chocolate and steamed milk.", 5.00),
    ("White Chocolate Mocha", "Hot Coffee", "Espresso with creamy white chocolate and milk.", 5.25),
    ("Hazelnut Latte", "Hot Coffee", "Espresso and steamed milk with hazelnut flavor.", 4.95),
    ("Brown Sugar Latte", "Hot Coffee", "Espresso, steamed milk and brown sugar.", 4.95),
    ("Flat White", "Hot Coffee", "Espresso topped with velvety steamed milk.", 4.50),
    ("Espresso", "Hot Coffee", "A bold and rich shot of espresso.", 2.75),
    ("Honey Cinnamon Latte", "Hot Coffee", "Espresso, steamed milk, honey and cinnamon.", 5.00),

    # DECAF COFFEE
    ("Decaf Vanilla Latte", "Decaf Coffee", "Decaf espresso, steamed milk and vanilla.", 4.75),
    ("Decaf Cappuccino", "Decaf Coffee", "Decaf espresso topped with creamy milk foam.", 4.25),
    ("Decaf Americano", "Decaf Coffee", "Decaf espresso with hot water.", 3.50),
    ("Decaf Caramel Latte", "Decaf Coffee", "Decaf espresso, steamed milk and caramel.", 4.95),
    ("Decaf Mocha", "Decaf Coffee", "Decaf espresso with chocolate and steamed milk.", 5.00),

    # ICED COFFEE
    ("Iced Vanilla Latte", "Iced Coffee", "Chilled espresso, milk and vanilla.", 5.00),
    ("Cold Brew", "Iced Coffee", "Smooth, slow-steeped refreshing coffee.", 4.25),
    ("Iced Caramel Macchiato", "Iced Coffee", "Espresso, chilled milk and caramel drizzle.", 5.25),
    ("Iced Mocha", "Iced Coffee", "Espresso, chocolate, milk and ice.", 5.00),
    ("Iced White Chocolate Mocha", "Iced Coffee", "Espresso and white chocolate over ice.", 5.25),
    ("Iced Brown Sugar Latte", "Iced Coffee", "Espresso, brown sugar and chilled milk.", 4.95),
    ("Iced Hazelnut Latte", "Iced Coffee", "Chilled espresso, milk and hazelnut flavor.", 4.95),
    ("Iced Americano", "Iced Coffee", "Espresso and cold water poured over ice.", 3.75),
    ("Iced Coffee", "Iced Coffee", "Freshly brewed coffee served chilled over ice.", 3.75),

    # SPECIALTY DRINKS
    ("Iced Matcha Latte", "Specialty Drinks", "Matcha blended with creamy milk.", 5.50),
    ("Hot Matcha Latte", "Specialty Drinks", "Smooth matcha with steamed milk.", 5.25),
    ("Chai Tea Latte", "Specialty Drinks", "Spiced chai tea with steamed milk.", 4.75),
    ("Iced Chai Latte", "Specialty Drinks", "Chai spices and milk served over ice.", 4.75),
    ("Hot Chocolate", "Specialty Drinks", "Rich chocolate blended with steamed milk.", 3.75),
    ("White Hot Chocolate", "Specialty Drinks", "Creamy white chocolate and steamed milk.", 4.00),
    ("Steamed Vanilla Milk", "Specialty Drinks", "Warm steamed milk with sweet vanilla.", 3.25),
    ("Iced Lavender Latte", "Specialty Drinks", "Espresso, milk and delicate lavender flavor.", 5.50),

    # TEA
    ("English Breakfast Tea", "Tea", "Classic black tea served hot.", 3.00),
    ("Earl Grey Tea", "Tea", "Black tea with fragrant bergamot.", 3.00),
    ("Chamomile Herbal Tea", "Tea", "A soothing herbal tea served hot.", 3.25),
    ("Peppermint Herbal Tea", "Tea", "Refreshing peppermint herbal tea.", 3.25),
    ("Green Tea", "Tea", "Light and refreshing green tea.", 3.00),
    ("Iced Black Tea", "Tea", "Freshly brewed black tea served over ice.", 3.25),
    ("Iced Green Tea", "Tea", "Light green tea served chilled over ice.", 3.25),
    ("Iced Peach Tea", "Tea", "Refreshing iced tea with peach flavor.", 3.75),

    # REFRESHERS
    ("Strawberry Refresher", "Refreshers", "A fruity strawberry drink served chilled.", 4.50),
    ("Mango Pineapple Refresher", "Refreshers", "A tropical blend of mango and pineapple.", 4.75),
    ("Peach Passionfruit Refresher", "Refreshers", "Peach and passionfruit flavors over ice.", 4.75),
    ("Lemonade", "Refreshers", "Classic refreshing lemonade served cold.", 3.50),

    # FRESH PASTRIES
    ("Butter Croissant", "Fresh Pastries", "Flaky, golden and freshly baked.", 3.50),
    ("Chocolate Chip Cookie", "Fresh Pastries", "Soft cookie filled with chocolate chips.", 2.75),
    ("Blueberry Muffin", "Fresh Pastries", "A soft muffin bursting with blueberries.", 3.25),
    ("Chocolate Croissant", "Fresh Pastries", "Flaky pastry filled with rich chocolate.", 3.75),
    ("Cinnamon Roll", "Fresh Pastries", "Soft cinnamon pastry with sweet icing.", 4.00),
    ("Banana Bread", "Fresh Pastries", "Moist banana bread with a homemade taste.", 3.25),
    ("Lemon Loaf", "Fresh Pastries", "Sweet lemon loaf with a bright citrus flavor.", 3.50),

    # BREAKFAST
    ("Egg and Cheese Sandwich", "Breakfast", "Egg and melted cheese on a toasted English muffin.", 5.25),
    ("Bacon, Egg and Cheese Sandwich", "Breakfast", "Crispy bacon, egg and cheese on a toasted muffin.", 6.25),
    ("Sausage, Egg and Cheese Sandwich", "Breakfast", "Savory sausage, egg and cheese on a breakfast muffin.", 6.50),
    ("Avocado Toast", "Breakfast", "Toasted bread topped with creamy avocado.", 5.75),
    ("Bagel with Cream Cheese", "Breakfast", "Toasted bagel served with cream cheese.", 3.75),
    ("Greek Yogurt Parfait", "Breakfast", "Creamy yogurt layered with fruit and granola.", 4.75),

    # SANDWICHES
    ("Turkey and Swiss Sandwich", "Sandwiches", "Turkey, Swiss cheese and fresh greens on bread.", 7.50),
    ("Ham and Cheddar Sandwich", "Sandwiches", "Ham and cheddar cheese on toasted bread.", 7.25),
    ("Chicken Pesto Sandwich", "Sandwiches", "Chicken, pesto and cheese on toasted bread.", 8.25),
    ("Caprese Sandwich", "Sandwiches", "Tomato, mozzarella and basil on fresh bread.", 7.50),
    ("Tuna Salad Sandwich", "Sandwiches", "Classic tuna salad served on fresh bread.", 7.25),
    ("Grilled Cheese", "Sandwiches", "Melted cheese between golden toasted bread.", 5.50),

    # DESSERTS
    ("Chocolate Brownie", "Desserts", "Rich, fudgy chocolate brownie.", 3.25),
    ("New York Cheesecake", "Desserts", "Classic creamy cheesecake with a buttery crust.", 4.75)
]

products = []

for name, category, description, price in menu_items:
    products.append({
        "name": name,
        "category": category,
        "description": description,
        "price": price
    })

PRODUCT_LOOKUP = {p["name"]: p for p in products}

CATEGORIES = [
    "All Items",
    "Hot Coffee",
    "Decaf Coffee",
    "Iced Coffee",
    "Specialty Drinks",
    "Tea",
    "Refreshers",
    "Fresh Pastries",
    "Breakfast",
    "Sandwiches",
    "Desserts"
]

# =========================================================
# 4. SESSION STATE
# =========================================================

defaults = {
    "selected_page": "Home",
    "cart": {},
    "order_history": [],
    "contact_messages": [],
    "barista_chat": [],
    "business_advice": "",
    "customer_accounts": {},
    "logged_in": False,
    "current_user": "",
    "is_owner": False,
    "show_barista": False,
    "show_welcome": True,
    "welcome_started": False,
    "welcome_start_time": 0
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# =========================================================
# 5. NAVIGATION AND CART FUNCTIONS
# =========================================================

def go_to_menu():
    st.session_state.selected_page = "Menu"


def go_to_cart():
    st.session_state.selected_page = "Cart"


def add_to_cart(product_name):
    current = st.session_state.cart.get(product_name, 0)
    st.session_state.cart[product_name] = current + 1


def increase_quantity(product_name):
    current = st.session_state.cart.get(product_name, 0)
    st.session_state.cart[product_name] = current + 1


def decrease_quantity(product_name):
    current = st.session_state.cart.get(product_name, 0)

    if current <= 1:
        st.session_state.cart.pop(product_name, None)
    else:
        st.session_state.cart[product_name] = current - 1


def remove_from_cart(product_name):
    st.session_state.cart.pop(product_name, None)


def clear_cart():
    st.session_state.cart = {}


def toggle_barista():
    st.session_state.show_barista = not st.session_state.show_barista


def logout():
    st.session_state.logged_in = False
    st.session_state.current_user = ""
    st.session_state.is_owner = False
    st.session_state.selected_page = "Home"
    st.session_state.show_barista = False
    st.session_state.barista_chat = []


# =========================================================
# 6. WEBSITE STYLING
# =========================================================

st.markdown("""
<style>

/* Fairlane's warm cream-and-brown color palette */
:root {
    --fairlane-cream: #F5EBDD;
    --fairlane-brown: #5A3828;
    --fairlane-dark-brown: #3B2921;
    --fairlane-medium-brown: #A87952;
    --fairlane-light-brown: #E8D7C5;
}

.stApp {
    background-color: var(--fairlane-cream);
}

/* Headings */
.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .stApp h6 {
    color: var(--fairlane-dark-brown) !important;
}

/* Cohesive brown text throughout the site */
.stApp p,
.stApp span,
.stApp label,
.stApp li,
.stApp [data-testid="stMarkdownContainer"],
.stApp [data-testid="stCaptionContainer"],
.stApp [data-testid="stMetricValue"],
.stApp [data-testid="stMetricLabel"],
.stApp [data-testid="stAlert"],
.stApp [data-testid="stRadio"] *,
.stApp [data-testid="stSelectbox"] *,
.stApp [data-testid="stTextInput"] *,
.stApp [data-testid="stTextArea"] *,
.stApp [data-testid="stNumberInput"] *,
.stApp [data-testid="stExpander"] *,
.stApp [data-testid="stDataFrame"] *,
.stApp [data-testid="stChatMessage"] * {
    color: var(--fairlane-brown) !important;
}

/* Keep the page background consistent */
header, [data-testid="stHeader"] {
    background-color: var(--fairlane-cream) !important;
}

/* Uniform menu card dimensions without pictures */
div[class*="st-key-menu_card_"] {
    height: 310px !important;
    min-height: 310px !important;
    max-height: 310px !important;
    overflow: hidden !important;
    background: #FFF9F2 !important;
    border: 1px solid #D7C1AA !important;
    border-radius: 12px !important;
    padding: 14px !important;
    box-sizing: border-box !important;
}

div[class*="st-key-menu_card_"] [data-testid="stVerticalBlock"] {
    height: 100% !important;
    gap: 0.35rem !important;
}

/* Product names and descriptions occupy consistent space */
.menu-product-name {
    color: var(--fairlane-dark-brown) !important;
    font-size: 1.08rem !important;
    font-weight: 700 !important;
    line-height: 1.25 !important;
    height: 46px !important;
    overflow: hidden !important;
    margin: 4px 0 2px 0 !important;
}

.menu-product-category {
    color: var(--fairlane-medium-brown) !important;
    font-size: 0.78rem !important;
    height: 18px !important;
    margin: 0 0 3px 0 !important;
}

.menu-product-description {
    color: var(--fairlane-brown) !important;
    font-size: 0.88rem !important;
    line-height: 1.3 !important;
    height: 48px !important;
    overflow: hidden !important;
    margin: 0 !important;
}

.menu-product-price {
    color: var(--fairlane-dark-brown) !important;
    font-size: 1.2rem !important;
    font-weight: 700 !important;
    margin: 5px 0 5px 0 !important;
}

/* Default buttons use brown text on a light brown background */
div.stButton > button,
div.stFormSubmitButton > button,
div[data-testid="stDownloadButton"] button {
    background-color: var(--fairlane-light-brown) !important;
    color: var(--fairlane-dark-brown) !important;
    border-radius: 8px !important;
    border: 1px solid #C9AD92 !important;
    padding: 10px 15px !important;
}

div.stButton > button p,
div.stFormSubmitButton > button p,
div[data-testid="stDownloadButton"] button p {
    color: var(--fairlane-dark-brown) !important;
}

/* Preserve white text only on Add to Cart, AI Barista, and View Cart */
div[class*="st-key-add_"] button,
div[class*="st-key-add_"] button p,
div[class*="st-key-ai_barista_float"] button,
div[class*="st-key-ai_barista_float"] button p,
div[class*="st-key-view_cart_button"] button,
div[class*="st-key-view_cart_button"] button p {
    background-color: var(--fairlane-dark-brown) !important;
    color: #FFFFFF !important;
    border-color: var(--fairlane-dark-brown) !important;
}

/* Button hover states */
div.stButton > button:hover,
div.stFormSubmitButton > button:hover,
div[data-testid="stDownloadButton"] button:hover {
    background-color: #D8BDA4 !important;
    color: var(--fairlane-dark-brown) !important;
    border-color: var(--fairlane-medium-brown) !important;
}

/* Keep the three specified buttons dark with white text on hover too */
div[class*="st-key-add_"] button:hover,
div[class*="st-key-ai_barista_float"] button:hover,
div[class*="st-key-view_cart_button"] button:hover {
    background-color: var(--fairlane-medium-brown) !important;
    color: #FFFFFF !important;
}

/* Quantity is centered and matches the Add to Cart brown */
.quantity-display {
    color: var(--fairlane-dark-brown) !important;
    text-align: center !important;
    font-size: 1.25rem !important;
    font-weight: 800 !important;
    line-height: 2.25rem !important;
    width: 100% !important;
    margin: 0 !important;
}

/* Floating AI Barista button */
div[class*="st-key-ai_barista_float"] {
    position: fixed !important;
    right: 22px !important;
    bottom: 20px !important;
    width: 175px !important;
    z-index: 99999 !important;
}

div[class*="st-key-ai_barista_float"] button {
    box-shadow: 0 4px 14px rgba(0,0,0,0.25) !important;
    border-radius: 30px !important;
}

/* AI welcome bubble */
.ai-welcome-bubble {
    position: fixed;
    right: 25px;
    bottom: 82px;
    z-index: 99998;
    background: #FFFFFF;
    color: var(--fairlane-dark-brown) !important;
    border: 2px solid var(--fairlane-medium-brown);
    border-radius: 18px;
    padding: 14px 18px;
    max-width: 260px;
    box-shadow: 0 4px 14px rgba(0,0,0,0.18);
    animation: welcomeFade 7s forwards;
    pointer-events: none;
}

@keyframes welcomeFade {
    0%, 80% { opacity: 1; }
    100% { opacity: 0; visibility: hidden; }
}

/* Floating chat panel */
div[class*="st-key-barista_panel"] {
    position: fixed !important;
    right: 20px !important;
    bottom: 85px !important;
    width: 350px !important;
    max-width: calc(100vw - 30px) !important;
    z-index: 99997 !important;
    background: #FFF9F2 !important;
    border: 2px solid var(--fairlane-medium-brown) !important;
    border-radius: 16px !important;
    padding: 14px !important;
    box-shadow: 0 6px 20px rgba(0,0,0,0.25) !important;
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# 7. LOGIN AND CREATE ACCOUNT
# =========================================================

if not st.session_state.logged_in:

    st.markdown(
        "<h1 style='text-align:center;'>FAIRLANE</h1>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<p style='text-align:center;letter-spacing:5px;'>"
        "COFFEE HOUSE</p>",
        unsafe_allow_html=True
    )

    st.divider()

    st.title("Welcome to Fairlane Coffee House")
    st.write("Please log in or create an account to continue.")

    login_tab, signup_tab = st.tabs(["Log In", "Create Account"])

    with login_tab:

        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")

            login_clicked = st.form_submit_button(
                "Log In",
                use_container_width=True
            )

        if login_clicked:

            if (
                username.strip().lower() == OWNER_USERNAME.lower()
                and password == OWNER_PASSWORD
            ):
                st.session_state.logged_in = True
                st.session_state.current_user = OWNER_USERNAME
                st.session_state.is_owner = True
                st.rerun()

            elif username in st.session_state.customer_accounts:

                saved_password = (
                    st.session_state.customer_accounts[username]
                )

                if password == saved_password:
                    st.session_state.logged_in = True
                    st.session_state.current_user = username
                    st.session_state.is_owner = False
                    st.rerun()
                else:
                    st.error("Incorrect username or password.")

            else:
                st.error("Account not found. Please create an account.")

    with signup_tab:

        with st.form("signup_form"):

            new_username = st.text_input("Choose a username")

            new_password = st.text_input(
                "Choose a password",
                type="password"
            )

            confirm_password = st.text_input(
                "Confirm password",
                type="password"
            )

            signup_clicked = st.form_submit_button(
                "Create Account",
                use_container_width=True
            )

        if signup_clicked:

            clean_username = new_username.strip()

            if not clean_username or not new_password:
                st.error("Please enter a username and password.")

            elif clean_username.lower() == OWNER_USERNAME.lower():
                st.error("That username is reserved.")

            elif clean_username in st.session_state.customer_accounts:
                st.error("That username already exists.")

            elif new_password != confirm_password:
                st.error("The passwords do not match.")

            else:
                st.session_state.customer_accounts[
                    clean_username
                ] = new_password

                st.success("Account created! Please log in.")

    st.info(
        "Class project demo: customer accounts are stored only "
        "in the current Streamlit session."
    )

    st.stop()


# =========================================================
# 8. WEBSITE HEADER
# =========================================================

st.markdown(
    "<h1 style='text-align:center;'>FAIRLANE</h1>",
    unsafe_allow_html=True
)

st.markdown(
    "<p style='text-align:center;letter-spacing:5px;'>"
    "COFFEE HOUSE</p>",
    unsafe_allow_html=True
)

st.markdown(
    f"<p style='text-align:center;'>Welcome, "
    f"{st.session_state.current_user}!</p>",
    unsafe_allow_html=True
)

st.divider()


# =========================================================
# 9. WEBSITE NAVIGATION
# =========================================================

pages = [
    "Home",
    "Menu",
    "Our Story",
    "Business Hours",
    "Contact",
    "Cart"
]

if st.session_state.is_owner:
    pages.append("AI Business Advisor")

page = st.radio(
    "Navigation",
    pages,
    horizontal=True,
    label_visibility="collapsed",
    key="selected_page"
)

cart_quantity = sum(st.session_state.cart.values())

st.button(
    f"🛒 View Cart ({cart_quantity})",
    key="view_cart_button",
    on_click=go_to_cart,
    use_container_width=True
)

st.divider()


# =========================================================
# 10. HOME PAGE
# =========================================================

if page == "Home":

    left, right = st.columns([1.2, 1])

    with left:

        st.caption("WELCOME TO FAIRLANE COFFEE HOUSE")

        st.title("A little moment, brewed just for you.")

        st.write("""
        Discover your new favorite coffee spot.

        Enjoy handcrafted coffee, freshly baked pastries,
        and a welcoming atmosphere designed for slowing
        down and enjoying the little things.
        """)

        st.button(
            "Explore Our Menu",
            on_click=go_to_menu
        )

    with right:

        st.image(
            "https://images.unsplash.com/photo-1495474472287-4d71bcdd2085?w=900",
            use_container_width=True
        )

    st.divider()

    st.header("A Coffee Experience Worth Savoring")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.subheader("☕ Quality Coffee")
        st.write("Carefully prepared drinks made for coffee lovers.")

    with col2:
        st.subheader("🥐 Fresh Pastries")
        st.write("Delicious treats to make your day a little sweeter.")

    with col3:
        st.subheader("🤎 Cozy Atmosphere")
        st.write("A welcoming space to relax, connect, and recharge.")

    st.divider()

    st.header("Come In and Stay Awhile")

    st.write(
        "Great coffee. Good company. Your favorite place to unwind."
    )


# =========================================================
# 11. MENU PAGE
# =========================================================

elif page == "Menu":

    st.title("Our Menu")

    st.write(
        "Made fresh. Served with love. Discover your Fairlane favorites."
    )

    st.divider()

    selected_category = st.selectbox(
        "Browse Menu Categories",
        CATEGORIES
    )

    if selected_category == "All Items":
        displayed_products = products
    else:
        displayed_products = [
            p for p in products
            if p["category"] == selected_category
        ]

    st.subheader(selected_category)

    columns = st.columns(3)

    for index, product in enumerate(displayed_products):

        with columns[index % 3]:

            with st.container(border=True, key=f"menu_card_{index}"):

                st.markdown(
                    f"<div class='menu-product-name'>{product['name']}</div>",
                    unsafe_allow_html=True
                )

                st.markdown(
                    f"<div class='menu-product-category'>{product['category']}</div>",
                    unsafe_allow_html=True
                )

                st.markdown(
                    f"<div class='menu-product-description'>"
                    f"{product['description']}</div>",
                    unsafe_allow_html=True
                )

                st.markdown(
                    f"<div class='menu-product-price'>"
                    f"${product['price']:.2f}</div>",
                    unsafe_allow_html=True
                )

                quantity = st.session_state.cart.get(
                    product["name"], 0
                )

                if quantity == 0:

                    st.button(
                        "Add to Cart",
                        key=f"add_{product['name']}",
                        on_click=add_to_cart,
                        args=(product["name"],),
                        use_container_width=True
                    )

                else:

                    minus_col, quantity_col, plus_col = st.columns(
                        [1, 1, 1]
                    )

                    with minus_col:
                        st.button(
                            "−",
                            key=f"minus_menu_{product['name']}",
                            on_click=decrease_quantity,
                            args=(product["name"],),
                            use_container_width=True
                        )

                    with quantity_col:
                        st.markdown(
                            f"<div class='quantity-display'>{quantity}</div>",
                            unsafe_allow_html=True
                        )

                    with plus_col:
                        st.button(
                            "+",
                            key=f"plus_menu_{product['name']}",
                            on_click=increase_quantity,
                            args=(product["name"],),
                            use_container_width=True
                        )

    st.divider()

    st.header("Fairlane Menu & Prices")

    for category in CATEGORIES[1:]:

        st.subheader(category)

        category_products = [
            p for p in products
            if p["category"] == category
        ]

        for product in category_products:

            col1, col2 = st.columns([4, 1])

            with col1:
                st.write(f"**{product['name']}**")

            with col2:
                st.write(f"**${product['price']:.2f}**")


# =========================================================
# 12. SHOPPING CART PAGE
# =========================================================

elif page == "Cart":

    st.title("Your Shopping Cart 🛒")

    st.write("Review your Fairlane Coffee House selections.")

    st.divider()

    cart = st.session_state.cart

    if not cart:

        st.info(
            "Your shopping cart is empty. "
            "Visit our menu to discover your favorites!"
        )

        st.button(
            "Browse Our Menu",
            on_click=go_to_menu
        )

    else:

        total = 0
        total_items = sum(cart.values())

        st.subheader(
            f"You have {total_items} item(s) in your cart."
        )

        for product_name, quantity in list(cart.items()):

            product = PRODUCT_LOOKUP.get(product_name)

            if product is None:
                continue

            subtotal = product["price"] * quantity
            total += subtotal

            col1, col2, col3, col4 = st.columns([3, 2, 1, 1])

            with col1:

                st.write(f"**{product_name}**")

                st.caption(f"${product['price']:.2f} each")

            with col2:

                minus_col, qty_col, plus_col = st.columns([1, 1, 1])

                with minus_col:
                    st.button(
                        "−",
                        key=f"cart_minus_{product_name}",
                        on_click=decrease_quantity,
                        args=(product_name,),
                        use_container_width=True
                    )

                with qty_col:
                    st.markdown(
                        f"<div class='quantity-display'>{quantity}</div>",
                        unsafe_allow_html=True
                    )

                with plus_col:
                    st.button(
                        "+",
                        key=f"cart_plus_{product_name}",
                        on_click=increase_quantity,
                        args=(product_name,),
                        use_container_width=True
                    )

            with col3:
                st.write(f"${subtotal:.2f}")

            with col4:
                st.button(
                    "Remove",
                    key=f"remove_{product_name}",
                    on_click=remove_from_cart,
                    args=(product_name,)
                )

        st.divider()

        st.subheader(f"Order Total: ${total:.2f}")

        st.caption("Taxes and additional charges are not included.")

        st.divider()

        st.subheader("Place Your Order")

        with st.form("checkout_form"):

            customer_name = st.text_input("Name for the order")

            order_type = st.radio(
                "Order type",
                ["Pickup", "Dine-in"],
                horizontal=True
            )

            special_instructions = st.text_area(
                "Special instructions (optional)"
            )

            place_order = st.form_submit_button(
                "Submit Demo Order",
                use_container_width=True
            )

            if place_order:

                if not customer_name.strip():

                    st.error("Please enter a name for your order.")

                else:

                    st.session_state.order_history.append({
                        "order_id": (
                            f"FH-{len(st.session_state.order_history)+1:04d}"
                        ),
                        "timestamp": datetime.now().strftime(
                            "%Y-%m-%d %H:%M:%S"
                        ),
                        "customer_name": customer_name.strip(),
                        "order_type": order_type,
                        "items": dict(cart),
                        "total": round(total, 2),
                        "special_instructions": (
                            special_instructions.strip()
                        )
                    })

                    clear_cart()

                    st.session_state.business_advice = ""

                    st.success(
                        "Your demo order has been submitted! "
                        "No payment was collected."
                    )

                    st.caption(
                        "This is a class-project transaction simulation, "
                        "not a real purchase."
                    )

                    st.rerun()

        st.button(
            "Continue Shopping",
            on_click=go_to_menu
        )

        st.button(
            "Clear Shopping Cart",
            on_click=clear_cart
        )


# =========================================================
# 13. OUR STORY PAGE
# =========================================================

elif page == "Our Story":

    st.title("Our Story")

    st.write("""
    At Fairlane Coffee House, we believe coffee is about
    more than just a drink.

    It's about creating a place where people can connect,
    relax, and enjoy life's everyday moments.

    Our goal is to provide quality coffee, delicious treats,
    and a comfortable atmosphere for everyone who walks
    through our doors.
    """)

    st.divider()

    st.subheader("Our Mission")

    st.write("""
    To bring people together through great coffee,
    warm hospitality, and memorable experiences.
    """)

    st.subheader("Our Values")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.write("☕ Quality")

    with col2:
        st.write("🤎 Community")

    with col3:
        st.write("🥐 Hospitality")


# =========================================================
# 14. BUSINESS HOURS PAGE
# =========================================================

elif page == "Business Hours":

    st.title("Business Hours")

    st.write(
        "Plan your next coffee break with Fairlane Coffee House."
    )

    st.info(
        "These are the class-project business hours listed for Fairlane."
    )

    hours = {
        "Monday": "7:00 AM – 6:00 PM",
        "Tuesday": "7:00 AM – 6:00 PM",
        "Wednesday": "7:00 AM – 6:00 PM",
        "Thursday": "7:00 AM – 6:00 PM",
        "Friday": "7:00 AM – 6:00 PM",
        "Saturday": "8:00 AM – 5:00 PM",
        "Sunday": "8:00 AM – 5:00 PM"
    }

    for day, hours_text in hours.items():

        col1, col2 = st.columns([1, 2])

        col1.write(f"**{day}**")

        col2.write(hours_text)


# =========================================================
# 15. CONTACT PAGE
# =========================================================

elif page == "Contact":

    st.title("Visit Fairlane Coffee House")

    st.write("We would love to hear from you!")

    st.divider()

    st.subheader("Contact Information")

    st.write("📍 Location: 123 Fairlane Rd")
    st.write("📞 Phone: 123-456-7890")
    st.write("✉️ Email: hello@fairlanecoffeehouse.com")

    st.divider()

    st.subheader("Business Hours")

    st.write("Monday - Friday: 7 AM - 6 PM")
    st.write("Saturday - Sunday: 8 AM - 5 PM")

    st.divider()

    st.subheader("Send Us a Message")

    with st.form("contact_form", clear_on_submit=True):

        contact_name = st.text_input("Your name")

        contact_email = st.text_input("Email address")

        contact_subject = st.selectbox(
            "How can we help?",
            ["General question", "Order inquiry", "Feedback", "Other"]
        )

        contact_message = st.text_area("Message")

        submitted = st.form_submit_button(
            "Submit Message",
            use_container_width=True
        )

        if submitted:

            if (
                not contact_name.strip()
                or not contact_email.strip()
                or not contact_message.strip()
            ):

                st.error(
                    "Please complete your name, email, and message."
                )

            elif not re.match(
                r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
                contact_email.strip()
            ):

                st.error("Please enter a valid email address.")

            else:

                st.session_state.contact_messages.append({
                    "timestamp": datetime.now().strftime(
                        "%Y-%m-%d %H:%M"
                    ),
                    "name": contact_name.strip(),
                    "email": contact_email.strip(),
                    "subject": contact_subject,
                    "message": contact_message.strip()
                })

                st.success(
                    "Thank you! Your message has been recorded in this demo."
                )

                st.caption(
                    "Messages are stored only in the current session."
                )


# =========================================================
# 16. AI BUSINESS ADVISOR - OWNER ONLY
# =========================================================

elif page == "AI Business Advisor":

    if not st.session_state.is_owner:

        st.error(
            "This page is only available to the coffee house owner."
        )

        st.stop()

    st.title("AI Business Advisor 📊")

    st.write(
        "Turn Fairlane's demo order history into business recommendations."
    )

    st.caption(
        "This analyzes orders recorded during the current app session. "
        "Restarting the app clears this demo data."
    )

    if st.session_state.order_history:

        orders_df = pd.DataFrame(
            st.session_state.order_history
        )

        metric_col1, metric_col2 = st.columns(2)

        with metric_col1:
            st.metric(
                "Recorded Orders",
                len(orders_df)
            )

        with metric_col2:
            st.metric(
                "Recorded Revenue",
                f"${orders_df['total'].sum():.2f}"
            )

        item_counts = {}

        for order in st.session_state.order_history:

            for item, quantity in order["items"].items():

                item_counts[item] = (
                    item_counts.get(item, 0) + quantity
                )

        bestsellers = sorted(
            item_counts.items(),
            key=lambda x: x[1],
            reverse=True
        )

        st.subheader("Sales Snapshot")

        st.dataframe(
            pd.DataFrame(
                bestsellers,
                columns=["Menu Item", "Units Sold"]
            ),
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        if st.button(
            "Generate AI Business Recommendations",
            use_container_width=True
        ):

            analysis_data = {
                "orders": st.session_state.order_history,
                "units_sold_by_item": item_counts,
                "menu": [
                    {
                        "name": p["name"],
                        "category": p["category"],
                        "price": p["price"]
                    }
                    for p in products
                ]
            }

            with st.spinner(
                "Your AI Business Advisor is analyzing your sales..."
            ):

                advice = ask_ollama(
                    prompt=(
                        "Analyze this Fairlane Coffee House demo sales data. "
                        "Provide: (1) evidence-based observations, "
                        "(2) two promotional ideas, "
                        "(3) one menu or inventory decision, "
                        "and (4) one experiment to run next. "
                        "Clearly label assumptions. Do not claim that "
                        "a small demo sample proves customer behavior. "
                        "Here is the data:\n"
                        + json.dumps(analysis_data, indent=2)
                    ),
                    system_instruction=(
                        "You are a practical small coffee-shop business "
                        "analyst for Fairlane Coffee House. "
                        "Base every recommendation on the provided data "
                        "and menu. Do not fabricate sales, costs, margins, "
                        "demographics, or inventory. "
                        "Give concise, actionable recommendations. "
                        "Use clear headings and explain your reasoning."
                    )
                )

            st.session_state.business_advice = advice

        if st.session_state.business_advice:

            st.subheader("AI Recommendations")

            st.markdown(
                st.session_state.business_advice
            )

        csv_data = orders_df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "Download Order Data (CSV)",
            csv_data,
            "fairlane_demo_orders.csv",
            "text/csv"
        )

    else:

        st.info(
            "No orders have been recorded yet. Place a demo order "
            "through the Cart page, then return here to analyze it."
        )


# =========================================================
# 17. FLOATING AI BARISTA
# =========================================================

# Display the welcome message once per session.

if not st.session_state.welcome_started:

    st.session_state.welcome_started = True

    st.session_state.welcome_start_time = time.time()

if (
    st.session_state.show_welcome
    and time.time() - st.session_state.welcome_start_time < 7
):

    st.markdown(
        """
        <div class="ai-welcome-bubble">
            ☕ Hi, I'm AI Barista!<br>
            I can help you find your new favorite drink.
        </div>
        """,
        unsafe_allow_html=True
    )

elif st.session_state.show_welcome:

    st.session_state.show_welcome = False


# Floating button stays available across website pages.

st.button(
    "☕ AI Barista",
    key="ai_barista_float",
    on_click=toggle_barista
)


# =========================================================
# 18. AI BARISTA CHAT PANEL
# =========================================================

if st.session_state.show_barista:

    with st.container(
        border=True,
        key="barista_panel"
    ):

        panel_col1, panel_col2 = st.columns([4, 1])

        with panel_col1:
            st.subheader("Fairlane AI Barista ☕")

        with panel_col2:

            if st.button(
                "✕",
                key="close_barista"
            ):

                st.session_state.show_barista = False

                st.rerun()

        st.caption(
            "Ask for drink recommendations or menu information. "
            "Please confirm allergy concerns with staff."
        )

        if not st.session_state.barista_chat:

            st.session_state.barista_chat.append({
                "role": "assistant",
                "content": (
                    "Hi! I'm Fairlane's AI Barista. "
                    "Tell me what flavors or coffee style you enjoy, "
                    "and I'll recommend something from our menu."
                )
            })

        # Display recent messages.

        for message in st.session_state.barista_chat[-8:]:

            with st.chat_message(message["role"]):

                st.write(message["content"])

        # Customer's new question.

        user_prompt = st.chat_input(
            "Ask AI Barista...",
            key="floating_barista_input"
        )

        if user_prompt:

            st.session_state.barista_chat.append({
                "role": "user",
                "content": user_prompt
            })

            menu_context = json.dumps(
                [
                    {
                        "name": p["name"],
                        "category": p["category"],
                        "description": p["description"],
                        "price": p["price"]
                    }
                    for p in products
                ],
                indent=2
            )

            recent_chat = "\n".join(
                [
                    f'{m["role"]}: {m["content"]}'
                    for m in st.session_state.barista_chat[-8:]
                ]
            )

            with st.spinner(
                "Your Fairlane AI Barista is preparing a response..."
            ):

                answer = ask_ollama(
                    prompt=(
                        "Customer conversation:\n"
                        + recent_chat
                        + "\n\nFairlane Coffee House menu data "
                        "(use only these items and prices):\n"
                        + menu_context
                    ),
                    system_instruction=(
                        "You are Fairlane Coffee House's friendly AI Barista. "
                        "Help customers choose drinks and food from the menu. "
                        "Recommend only menu items listed in the provided data. "
                        "Do not invent prices, ingredients, allergens, "
                        "or business policies. "
                        "If asked about allergies, tell the customer to "
                        "confirm ingredients and cross-contact concerns "
                        "directly with staff. "
                        "Be warm, welcoming, and conversational. "
                        "Keep responses helpful and reasonably concise."
                    )
                )

            st.session_state.barista_chat.append({
                "role": "assistant",
                "content": answer
            })

            st.rerun()


# =========================================================
# 19. LOG OUT AND WEBSITE FOOTER
# =========================================================

st.divider()

logout_col1, logout_col2 = st.columns([1, 5])

with logout_col1:

    st.button(
        "Log Out",
        on_click=logout
    )

st.markdown(
    """
    <p style='text-align:center;'>
        FAIRLANE COFFEE HOUSE<br>
        Freshly Brewed With Love ☕
    </p>
    """,
    unsafe_allow_html=True
)


