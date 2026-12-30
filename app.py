# app.py: the single entry point. Start it with: streamlit run app.py
# It runs on every page switch, so page settings and navigation live here, once.
import streamlit as st

st.set_page_config(page_title='EV charging in Germany', page_icon=':material/ev_station:', layout='wide')

# Page titles are questions, as an EV driver would ask them
page = st.navigation([
    st.Page('app_pages/district.py', title='How good is charging where you live?', icon=':material/location_on:', default=True),
    st.Page('app_pages/operators.py', title='Who runs the stations near you?', icon=':material/apartment:'),
    st.Page('app_pages/payment.py', title='Can you pay by card?', icon=':material/credit_card:'),
], position='top')

page.run()

st.caption('Charging stations: Bundesnetzagentur, Ladesäulenregister, 8 December 2026 (CC BY 4.0). '
           'Population: Destatis, GV-ISys, 31 December 2024. '
           'Normal: up to 22 kW. Fast: more than 22 kW. Very fast: 150 kW or more.')
