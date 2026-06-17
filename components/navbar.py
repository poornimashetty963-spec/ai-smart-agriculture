import streamlit as st

NAV_ITEMS = [
    {"id": "home",    "label": "Home",    "icon": "🏠"},
    {"id": "crop",    "label": "Crop AI", "icon": "🌾"},
    {"id": "yield",   "label": "Yield",   "icon": "📈"},
    {"id": "soil",    "label": "Soil",    "icon": "🌱"},
    {"id": "weather", "label": "Weather", "icon": "☁️"},
    {"id": "disease", "label": "Disease", "icon": "🦠"},
    {"id": "advisor", "label": "Advisor", "icon": "🧑‍🌾"},
    {"id": "risk",    "label": "Risk",    "icon": "⚠️"},
    {"id": "farm_records","label": "Farm Rec","icon": "🗄️"},
    {"id": "about",   "label": "About",   "icon": "ℹ️"},
]


def navigate_to(page_id):
    st.session_state.page = page_id
    st.rerun()


def render_bottom_nav():
    current = st.session_state.get("page", "home")

    items_html = ""
    for item in NAV_ITEMS:
        active = "active" if item["id"] == current else ""
        items_html += f"""
        <div class="bnav-item {active}" onclick="navigateTo('{item['id']}')">
            <div class="bnav-icon">{item['icon']}</div>
            <div class="bnav-label">{item['label']}</div>
        </div>
        """

    st.markdown(f"""
    <div class="bnav-container">
        {items_html}
    </div>

    <script>
    function navigateTo(page) {{
        const params = new URLSearchParams(window.location.search);
        params.set('nav', page);
        const newUrl = window.location.pathname + '?' + params.toString();
        window.history.pushState({{page: page}}, '', newUrl);
        window.dispatchEvent(new Event('popstate'));
    }}
    </script>
    """, unsafe_allow_html=True)

    params = st.query_params
    if "nav" in params:
        nav_page = params["nav"]
        if nav_page != current:
            st.session_state.page = nav_page
            st.rerun()
