import streamlit as st

st.set_page_config(page_title="Test Nav", page_icon="🔬", layout="wide")

def page1():
    st.title("Page 1")
    st.write("This is page 1 - click sidebar to see Page 2")

def page2():
    st.title("Page 2")
    st.write("This is page 2")

pg = st.navigation([
    st.Page(page1, title="Page One", icon="1️⃣", default=True),
    st.Page(page2, title="Page Two", icon="2️⃣"),
])

pg.run()
