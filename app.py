import streamlit as st
import sqlite3
from datetime import datetime, date
import pandas as pd

# ------------------ Database Setup ------------------
def init_db():
    conn = sqlite3.connect('food_items.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS food (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            quantity TEXT,
            expiry_date TEXT NOT NULL,
            category TEXT
        )
    ''')
    conn.commit()
    conn.close()

# ------------------ Helper Functions ------------------
def add_food(name, quantity, expiry_date, category):
    conn = sqlite3.connect('food_items.db')
    c = conn.cursor()
    c.execute("INSERT INTO food (name, quantity, expiry_date, category) VALUES (?, ?, ?, ?)",
              (name, quantity, expiry_date, category))
    conn.commit()
    conn.close()

def get_all_food():
    conn = sqlite3.connect('food_items.db')
    df = pd.read_sql_query("SELECT * FROM food ORDER BY expiry_date ASC", conn)
    conn.close()
    return df

def delete_food(item_id):
    conn = sqlite3.connect('food_items.db')
    c = conn.cursor()
    c.execute("DELETE FROM food WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()

def get_expiring_soon(days=7):
    today = date.today().isoformat()
    conn = sqlite3.connect('food_items.db')
    query = """
        SELECT * FROM food 
        WHERE expiry_date <= date(?, '+' || ? || ' days')
        ORDER BY expiry_date ASC
    """
    df = pd.read_sql_query(query, conn, params=(today, days))
    conn.close()
    return df

# ------------------ Main Streamlit App ------------------
init_db()

st.set_page_config(page_title="Smart Food Expiry Tracker 🍎", layout="centered")
st.title("🍎 Smart Food Expiry Tracker")
st.markdown("Track your food items and reduce waste with timely alerts!")

# Sidebar Navigation
menu = st.sidebar.selectbox("Menu", ["Add Food Item", "View All Items", "Expiring Soon Alerts"])

if menu == "Add Food Item":
    st.subheader("Add New Food Item")
    
    with st.form("add_form"):
        name = st.text_input("Food Name *", placeholder="e.g., Milk, Bread, Chicken")
        quantity = st.text_input("Quantity", placeholder="e.g., 1 liter, 500g, 2 packs")
        expiry = st.date_input("Expiry Date *", min_value=date.today())
        category = st.selectbox("Category", ["Dairy", "Bakery", "Meat", "Vegetables", "Fruits", "Pantry", "Other"])
        
        submitted = st.form_submit_button("Add Item")
        
        if submitted:
            if name.strip() == "":
                st.error("Food name is required!")
            else:
                add_food(name.strip(), quantity.strip(), expiry.isoformat(), category)
                st.success(f"✅ {name} added successfully!")

elif menu == "View All Items":
    st.subheader("All Food Items")
    df = get_all_food()
    
    if df.empty:
        st.info("No food items added yet. Start adding some!")
    else:
        # Add a nice status column
        today = date.today()
        df['Days Left'] = df['expiry_date'].apply(lambda x: (date.fromisoformat(x) - today).days)
        df['Status'] = df['Days Left'].apply(lambda d: "🟢 Fresh" if d > 7 else "🟡 Expiring Soon" if d > 0 else "🔴 Expired")
        
        st.dataframe(df[['name', 'quantity', 'expiry_date', 'category', 'Days Left', 'Status']], 
                     use_container_width=True, hide_index=True)
        
        # Delete option
        st.subheader("Delete an Item")
        item_to_delete = st.selectbox("Select item to delete", 
                                      options=df['id'], 
                                      format_func=lambda x: f"{df[df['id']==x]['name'].values[0]} ({df[df['id']==x]['expiry_date'].values[0]})")
        
        if st.button("Delete Selected Item"):
            delete_food(item_to_delete)
            st.success("Item deleted!")
            st.rerun()

elif menu == "Expiring Soon Alerts":
    st.subheader("🚨 Expiring Soon Alerts (within 7 days)")
    expiring_df = get_expiring_soon(days=7)
    
    if expiring_df.empty:
        st.success("🎉 No items are expiring in the next 7 days. Great job!")
    else:
        expiring_df['Days Left'] = expiring_df['expiry_date'].apply(
            lambda x: (date.fromisoformat(x) - date.today()).days
        )
        st.dataframe(expiring_df[['name', 'quantity', 'expiry_date', 'category', 'Days Left']], 
                     use_container_width=True, hide_index=True)
        
        st.warning(f"⚠️ {len(expiring_df)} item(s) need attention soon!")

# Footer
st.caption("Smart Food Expiry Tracker |  Reduce Food Waste 💚")