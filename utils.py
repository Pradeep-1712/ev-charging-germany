# utils.py: shared by every page. Data loading, the district filter and the chart style are written here once.
import re
from pathlib import Path

import pandas as pd
import streamlit as st

DATA = Path(__file__).resolve().parent / 'data'
BLUE, GREY, LIGHT, SAND, TEXT = '#0072B2', '#8A949B', '#D5DADD', '#F3E3B3', '#2C3E50'
ENGLISH = {'München': 'Munich (München)', 'Köln': 'Cologne (Köln)', 'Nürnberg': 'Nuremberg (Nürnberg)'}
STUTTGART = '08111'


@st.cache_data
def load_districts():
    df = pd.read_csv(DATA / 'districts_clean.csv', dtype={'district_code': str})
    df['normal_per_10k'] = (df['points'] - df['fast_points']) / df['population'] * 10_000
    df['fast_per_10k'] = df['fast_points'] / df['population'] * 10_000
    df['points_per_10k'] = df['points'] / df['population'] * 10_000

    # Short names. Some cities share their name with the rural district around them, so those get a label.
    name = df['district'].str.split(',').str[0]
    label = df['is_city'].map({True: ', city', False: ', rural district'})
    df['name'] = name.where(~(df['is_city'] & name.isin(ENGLISH)), name.map(ENGLISH))
    df['name'] = df['name'].where(~name.duplicated(keep=False), df['name'] + label)
    return df.set_index('district_code')


@st.cache_data
def load_stations():
    df = pd.read_csv(DATA / 'stations_clean.csv', dtype={'district_code': str}, parse_dates=['opened'],
                     usecols=['operator', 'opened', 'district_code', 'state', 'is_city', 'lat', 'lon', 'points',
                              'fast_points', 'very_fast_points', 'max_kw', 'takes_card'])
    df['speed'] = (df['fast_points'] > 0).map({True: 'Fast', False: 'Normal'})
    # Three groups, because "unknown" is not the same as "no"
    df['payment'] = df['takes_card'].astype(str).map({'True': 'yes', 'False': 'no'}).fillna('unknown')
    return df.drop(columns='takes_card')


@st.cache_data
def operator_points(speed):
    """Charging points of every operator in every district, for one speed"""
    df = load_stations()
    points = {'All': df['points'], 'Normal': df['points'] - df['fast_points'],
              'Fast': df['fast_points'], 'Very fast': df['very_fast_points']}[speed]
    table = df.assign(count=points).groupby(['district_code', 'operator'])['count'].sum()
    return table[table > 0]


SHORT_NAMES = {'EnBW mobility+ AG und Co.KG': 'EnBW', 'Tesla Germany GmbH': 'Tesla', 'BP Europa SE': 'BP (Aral)',
               'Shell Deutschland GmbH': 'Shell', 'Lidl Dienstleistung GmbH & Co. KG': 'Lidl', 'N-ERGIE Aktiengesellschaft': 'N-ERGIE',
               'ALDI SÜD Immobilienverwaltungs-SE & Co. oHG': 'ALDI Süd', 'ALDI Nord Deutschland Stiftung & Co. KG': 'ALDI Nord',
               'Kaufland Dienstleistung GmbH & Co. KG': 'Kaufland', 'TankE GmbH': 'TankE',
               'TotalEnergies Charging Solutions Deutschland GmbH': 'TotalEnergies',
               'ubitricity Gesellschaft für verteilte Energiesysteme mbH': 'ubitricity'}
LEGAL_FORMS = re.compile(r'(\s+(GmbH|mbH|AG|SE|KG|oHG|OHG|KGaA|AöR|eG|e\.\s?G\.|e\.\s?V\.|e\.K\.|S\.r\.l\.|&|und|Co\.?|Co\.\s?KG|Stiftung))+$')


def short_name(operator, longest=60):
    """Company name without its legal form, cut if it is longer than the space for it"""
    name = SHORT_NAMES.get(operator) or LEGAL_FORMS.sub('', operator)
    return name if len(name) <= longest else name[:longest - 1].rstrip() + '…'


def per_10k(df):
    """Points per 10,000 residents for a group of districts (total points / total residents)."""
    normal = (df['points'] - df['fast_points']).sum()
    return pd.Series({'points': df['points'].sum(), 'normal': normal, 'fast': df['fast_points'].sum()}) / df['population'].sum() * 10_000


EVERYWHERE = 'All of Germany'


def save(name):
    """Streamlit forgets a widget when the page changes. So every choice is copied to a second name,
    and the widgets start from that copy each time."""
    st.session_state[name] = st.session_state[f'{name}_filter']


def pick_state(districts):
    """State filter in the sidebar, the same on every page"""
    memory = st.session_state
    memory.setdefault('state', EVERYWHERE)
    memory['state_filter'] = memory['state']
    return st.sidebar.selectbox('State', [EVERYWHERE] + sorted(districts['state'].unique()), key='state_filter',
                                on_change=save, args=('state',))


def pick_district(districts):
    """State and district filter in the sidebar. The choice is kept when the user changes the page."""
    memory = st.session_state
    state = pick_state(districts)
    options = districts if state == EVERYWHERE else districts[districts['state'] == state]
    memory.setdefault('district', STUTTGART)
    if memory['district'] not in options.index:
        memory['district'] = options['population'].idxmax()             # start with the biggest district of the new state
    memory['district_filter'] = memory['district']
    return st.sidebar.selectbox('City or district', options['name'].sort_values().index.tolist(), key='district_filter',
                                format_func=options['name'].get, help='Click and type to search.',
                                on_change=save, args=('district',))


def clean_style(fig, height):
    """The notebook style for the dashboard. Titles are Streamlit text, so they also fit on a phone."""
    fig.update_layout(template='plotly_white', height=height, showlegend=False, font=dict(family='Arial', size=14, color=TEXT),
                      margin=dict(l=10, r=10, t=10, b=10), hoverlabel=dict(bgcolor='white', font_size=13))
    fig.update_xaxes(showgrid=False, zeroline=False)
    fig.update_yaxes(showgrid=False, zeroline=False)
    return fig
