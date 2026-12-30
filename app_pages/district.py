# Page 1: how good is charging in one district, compared with the others? (Questions 2 and 3 of the notebook)
import numpy as np
import plotly.graph_objects as go
import streamlit as st

from utils import BLUE, GREY, clean_style, load_districts, load_stations, per_10k, pick_district

districts, stations = load_districts(), load_stations()
germany = per_10k(districts)

# ---- Filters
code = pick_district(districts)
here = districts.loc[code]
name = here['name']

groups = {'All districts': districts,
          'Cities' if here['is_city'] else 'Rural districts': districts[districts['is_city'] == here['is_city']]}
if (districts['state'] == here['state']).sum() > 1:                       # Berlin and Hamburg are a state of their own
    groups[here['state']] = districts[districts['state'] == here['state']]
group_name = st.sidebar.radio('Compare with', list(groups))
group = groups[group_name]

# ---- The message and the numbers for Germany
st.title('How good is charging where you live?')
st.markdown(f'Germany has **{len(stations):,} public charging stations** with **{districts["points"].sum():,} charging points**, '
            f'and {districts["fast_points"].sum() / districts["points"].sum():.0%} of the points are fast. '
            'But where you live decides how many you have and how fast they are.')


# ---- The headline for the chosen district
def level(column):
    """many = top third of the 400 districts, few = bottom third"""
    share_below = (districts[column] < here[column]).mean()
    return 'many' if share_below >= 2 / 3 else 'few' if share_below < 1 / 3 else 'an average number of'


normal, fast = level('normal_per_10k'), level('fast_per_10k')
if normal == fast:
    headline = f'{name} has {normal} normal and {normal} fast charging points'
else:
    headline = f'{name} has {normal} normal charging points {"but" if {normal, fast} == {"many", "few"} else "and"} {fast} fast ones'
st.subheader(headline, help='For its number of residents. Many: in the top third of the 400 districts. Few: in the bottom third.')


def compare(value, average):
    """Text and colour of the small line below a number: blue = above Germany, orange = below"""
    change = value / average - 1
    return dict(delta=f'{change:+.0%} vs Germany ({average:.1f})', delta_color='blue' if change >= 0 else 'orange',
                help='Charging points per 10,000 residents')


rank = int((group['fast_per_10k'] > here['fast_per_10k']).sum()) + 1
c1, c2, c3, c4 = st.columns(4)
c1.metric('Charging points', f'{here["points"]:,}', f'{here["fast_points"]:,} of them fast', delta_color='off', delta_arrow='off', border=True)
c2.metric('Normal points per 10,000', f'{here["normal_per_10k"]:.1f}', **compare(here['normal_per_10k'], germany['normal']), border=True)
c3.metric('Fast points per 10,000', f'{here["fast_per_10k"]:.1f}', **compare(here['fast_per_10k'], germany['fast']), border=True)
c4.metric('Rank for fast points', f'{rank} of {len(group)}', group_name, delta_color='off', delta_arrow='off', border=True,
          help='Rank 1 has the most fast points per resident.')

left, right = st.columns(2, gap='large')

# ---- Chart 1: all districts of the group, normal against fast
with left:
    # The message must be true for the chosen group: how strongly do normal and fast points rise together?
    link = group[['normal_per_10k', 'fast_per_10k']].corr('spearman').iloc[0, 1]
    if len(group) < 10:
        message = f'Normal and fast points in {group_name}'                 # too few districts for a statement
    elif link < 0.4:
        message = 'More normal points do not mean more fast points'
    else:
        message = f'In {group_name}, districts with more normal points often have more fast ones too'
    st.markdown(f'**{message}**  \n:gray[Each dot is one district.] :blue[**{name}**] '
                ':gray[against the others, points per 10,000 residents]')
    others = group.drop(code)
    fig = go.Figure()
    fig.add_vline(x=germany['normal'], line=dict(color=GREY, width=1.5, dash='dash'))
    fig.add_hline(y=germany['fast'], line=dict(color=GREY, width=1.5, dash='dash'))
    hover = '<b>%{text}</b><br>%{x:.1f} normal, %{y:.1f} fast points per 10,000 residents<extra></extra>'
    fig.add_scatter(x=others['normal_per_10k'], y=others['fast_per_10k'], text=others['name'], mode='markers', hovertemplate=hover,
                    marker=dict(color='#B4BCC1', size=8, opacity=0.65))
    on_right = here['normal_per_10k'] > 50
    fig.add_scatter(x=[here['normal_per_10k']], y=[here['fast_per_10k']], text=[name], mode='markers', hovertemplate=hover,
                    marker=dict(color=BLUE, size=16, line=dict(color='white', width=2)))
    fig.add_annotation(x=here['normal_per_10k'], y=here['fast_per_10k'], text=f'<b>{name}</b>', showarrow=False, bgcolor='rgba(255,255,255,0.8)',
                       xanchor='right' if on_right else 'left', xshift=-12 if on_right else 12, font=dict(color=BLUE, size=14))
    fig.add_annotation(x=1, xref='paper', xanchor='right', y=germany['fast'], yanchor='bottom', showarrow=False,
                       text=f'Germany: {germany["fast"]:.1f} fast', font=dict(color='#6B757B', size=12))
    fig.add_annotation(x=germany['normal'], xanchor='left', xshift=4, y=1, yref='paper', yanchor='top', showarrow=False,
                       text=f'Germany: {germany["normal"]:.1f} normal', font=dict(color='#6B757B', size=12))
    clean_style(fig, 460)
    # The axes stay the same for every choice, so districts can be compared
    fig.update_xaxes(title='Normal points per 10,000 residents', range=[0, districts['normal_per_10k'].max() * 1.04])
    fig.update_yaxes(title='Fast points per 10,000 residents', range=[0, districts['fast_per_10k'].max() * 1.08])
    st.plotly_chart(fig, theme=None, config={'displayModeBar': False}, key='scatter')

# ---- Chart 2: the map of the district
with right:
    title = st.container()
    speed = st.segmented_control('Show stations', ['All', 'Normal', 'Fast', 'Very fast'], default='All', required=True,
                                 label_visibility='collapsed')
    local = stations[stations['district_code'] == code]
    shown = {'All': local, 'Normal': local[local['fast_points'] == 0], 'Fast': local[local['fast_points'] > 0],
             'Very fast': local[local['very_fast_points'] > 0]}[speed]

    # Several stations often stand at the same place: one dot per place
    places = (shown.dropna(subset=['lat', 'lon']).groupby(['lat', 'lon'])
              .agg(stations=('points', 'size'), points=('points', 'sum'), fast=('fast_points', 'sum'), max_kw=('max_kw', 'max'),
                   operator=('operator', 'first'), operators=('operator', 'nunique')).reset_index())
    places['who'] = places['operator'].where(places['operators'] == 1, places['operators'].astype(str) + ' operators')
    title.markdown(f'**{len(places):,} places to charge in {name}**  \n:gray[Places with a] :blue[**fast point**] '
                   ':gray[and places with **normal points** only. Bigger dot: more points]')

    if places.empty:
        st.info(f'The register shows no such stations in {name}.')
    else:
        fig = go.Figure()
        for part, colour in [(places[places['fast'] == 0], '#6B757B'), (places[places['fast'] > 0], BLUE)]:
            fig.add_scattermap(lat=part['lat'], lon=part['lon'], mode='markers', customdata=part[['who', 'points', 'fast', 'max_kw']],
                               marker=dict(color=colour, opacity=0.75, size=np.sqrt(part['points']).clip(1.4, 6) * 3.6),
                               hovertemplate='<b>%{customdata[0]}</b><br>%{customdata[1]} points, %{customdata[2]} of them fast'
                                             '<br>up to %{customdata[3]:.0f} kW<extra></extra>')
        # Zoom so that all stations of the district fit, also when a speed filter is active
        area = local.dropna(subset=['lat', 'lon'])
        lat, lon = [(area[c].min(), area[c].max()) for c in ('lat', 'lon')]
        middle = dict(lat=sum(lat) / 2, lon=sum(lon) / 2)
        zoom = min(np.log2(360 * 480 / 512 / max(lon[1] - lon[0], 0.02)),
                   np.log2(360 * 380 / 512 * np.cos(np.radians(middle['lat'])) / max(lat[1] - lat[0], 0.02)))
        clean_style(fig, 414)
        fig.update_layout(map=dict(style='carto-positron', center=middle, zoom=zoom), margin=dict(l=0, r=0, t=0, b=0), uirevision=code)
        st.plotly_chart(fig, theme=None, config={'displayModeBar': False, 'scrollZoom': True}, key='map')
    missing = int(shown['lat'].isna().sum())
    if missing:
        st.caption(f'{missing} {"station is" if missing == 1 else "stations are"} not on the map, because the location in the register is unclear.')
