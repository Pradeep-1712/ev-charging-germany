# Page 3: can you pay by credit or debit card? (Questions 9 and 11 of the notebook)
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from utils import BLUE, EVERYWHERE, GREY, LIGHT, SAND, TEXT, clean_style, load_districts, load_stations, pick_state

RULE = pd.Timestamp('2024-04-13')
districts, stations = load_districts(), load_stations()

# ---- Filters
state = pick_state(districts)
if state != EVERYWHERE:
    districts, stations = districts[districts['state'] == state], stations[stations['state'] == state]
area = 'Germany' if state == EVERYWHERE else state
place = area
if districts['is_city'].nunique() == 2:                    # Berlin, Bremen and Hamburg have only cities, Saarland has none
    kind = st.sidebar.radio('Place', ['Cities and rural districts', 'Cities', 'Rural districts'])
    if kind != 'Cities and rural districts':
        is_city = kind == 'Cities'
        districts, stations = districts[districts['is_city'] == is_city], stations[stations['is_city'] == is_city]
        place = f'{"the cities" if is_city else "the rural districts"} of {area}'

# ---- Key numbers. Shares of the stations where payment is known
known = stations[stations['payment'] != 'unknown'].assign(card=lambda df: (df['payment'] == 'yes') * 100)
card = known.groupby('speed')['card'].mean()
newest = known[(known['opened'].dt.year == 2026) & (known['speed'] == 'Fast')]['card'].mean()

st.title('Can you pay by card?')
st.markdown('If a station takes cards, you need no app and no contract. **The speed of the station matters more than the place.**')
st.subheader(f'In {place}, {card["Fast"]:.0f}% of fast stations take cards, but only {card["Normal"]:.0f}% of normal ones')

c1, c2, c3, c4 = st.columns(4)
grey = dict(delta_color='off', delta_arrow='off', border=True)
base = 'Credit or debit card. Share of the stations where payment is known.'
c1.metric('Fast stations', f'{card["Fast"]:.0f}%', 'take cards', help=base, **grey)
c2.metric('Normal stations', f'{card["Normal"]:.0f}%', 'take cards', help=base, **grey)
c3.metric('Fast stations opened in 2026', f'{newest:.0f}%', 'take cards', **grey, help='Share of the fast stations opened in 2026 that take cards.')
c4.metric('Payment unknown', f'{(stations["payment"] == "unknown").mean():.0%}', 'of all stations', **grey,
          help='Share of all stations whose operator did not report any payment method.')

when, where = st.tabs(['How has it changed?', 'Where is it hardest?'])


# ---- Tab 1: new stations over time
def card_by_period(new):
    """Share of new stations with card payment. Short periods if there are enough stations, longer ones if not."""
    year, month = new['opened'].dt.year, new['opened'].dt.month
    for name, months in [('quarter', 3), ('half-year', 6), ('year', 12)]:
        start = pd.to_datetime(dict(year=year, month=(month - 1) // months * months + 1, day=1))
        table = new.groupby([start, 'speed'])['card'].agg(['mean', 'size']).unstack()
        if len(table) and table['size'].fillna(0).min().min() >= 20:
            break
    table.index = table.index + pd.Timedelta(days=months * 15)                # the middle of the period
    return table['mean'].where(table['size'] >= 10), name


with when:
    # Tesla is left out, because its opening dates in the register are not reliable
    new = known[(known['opened'] >= '2022-01-01') & (known['operator'] != 'Tesla Germany GmbH')]
    lines, period = card_by_period(new)
    st.markdown(f'**Since the EU rule of April 2024, new fast stations almost always take cards**  \n:gray[Share of new] :blue[**fast**] '
                f':gray[and **normal** stations with card payment in {place}, by {period} of opening. '
                'The rule: from 13 April 2024, new points of 50 kW or more must take cards]')
    fig = go.Figure()
    for speed, colour, text_colour, width in [('Normal', GREY, '#6B757B', 3), ('Fast', BLUE, BLUE, 4)]:
        line = lines[speed].dropna()
        if line.empty:
            continue
        fig.add_scatter(x=line.index, y=line, mode='lines+markers', line=dict(color=colour, width=width), marker=dict(size=7),
                        hovertemplate=f'{speed} stations, around %{{x|%b %Y}}: %{{y:.0f}}%<extra></extra>')
        fig.add_annotation(x=line.index[-1], y=line.iloc[-1], text=f'<b>{speed}: {line.iloc[-1]:.0f}%</b>', xanchor='left', xshift=10,
                           showarrow=False, font=dict(color=text_colour, size=14))
    fig.add_vline(x=RULE, line=dict(color=TEXT, width=1.5, dash='dash'))
    fig.add_annotation(x=RULE, y=92, xanchor='right', yanchor='top', xshift=-8, align='right', showarrow=False, font_size=13,
                       text='<b>EU rule</b><br>April 2024')
    clean_style(fig, 430)
    fig.update_layout(margin=dict(l=10, r=100, t=10, b=10))
    fig.update_xaxes(range=['2021-11-15', '2026-12-20'], tickvals=[f'{y}-01-01' for y in range(2022, 2027)], ticktext=list(range(2022, 2027)))
    fig.update_yaxes(range=[-3, 106], tickvals=[0, 25, 50, 75, 100], ticktext=['0%', '25%', '50%', '75%', '100%'])
    st.plotly_chart(fig, theme=None, config={'displayModeBar': False}, key='time')
    note = 'Periods with fewer than 10 new stations are left out. ' if lines.isna().any().any() else ''
    st.caption(note + 'Payment as registered on 8 December 2026. Without Tesla, because its opening dates are not reliable. '
               'From 1 January 2027, older points of 50 kW or more must take cards too '
               '([Nationale Leitstelle Ladeinfrastruktur](https://nationale-leitstelle.de/en/bestand-ausbau/afir/)).')

# ---- Tab 2: the biggest places, normal against fast stations
with where:
    biggest = districts.nlargest(10, 'population')
    shares = (stations[stations['district_code'].isin(biggest.index)].groupby(['speed', 'district_code'])['payment']
              .value_counts(normalize=True).unstack(fill_value=0).reindex(columns=['yes', 'unknown', 'no'], fill_value=0) * 100)
    order = shares.loc['Normal'].sort_values(['yes', 'unknown']).index
    names = biggest['name'].map(lambda n: n if len(n) <= 22 else n[:21].rstrip() + '…')
    worst = shares.loc['Normal'].loc[order[0]]

    if len(biggest) > 1:
        st.markdown(f'**{biggest.loc[order[0], "name"]} has the lowest share: {worst["yes"]:.0f}% of its normal stations are known to take cards**')
    else:
        st.markdown(f'**{worst["yes"]:.0f}% of the normal stations in {biggest["name"].iloc[0]} are known to take cards**')
    what = 'cities' if biggest['is_city'].all() else 'districts'
    st.markdown((f':gray[The {len(biggest)} {what} with the most residents in {area}. ' if len(biggest) > 1 else ':gray[')
                + 'Normal and fast stations by payment:] :blue[**takes cards**]:gray[,] :yellow[**unknown**]:gray[, **no cards**]')

    fig = make_subplots(rows=1, cols=2, shared_yaxes=True, horizontal_spacing=0.06)
    rows = list(range(len(order)))
    for col, speed in [(1, 'Normal'), (2, 'Fast')]:
        part = shares.loc[speed].reindex(order).fillna(0)
        for column, label, colour in [('yes', 'take cards', BLUE), ('unknown', 'unknown', SAND), ('no', 'no cards', LIGHT)]:
            fig.add_bar(row=1, col=col, orientation='h', x=part[column], y=rows, width=0.72, customdata=biggest.loc[order, 'name'],
                        marker=dict(color=colour, line=dict(color='white', width=1)),
                        hovertemplate=f'<b>%{{customdata}}</b>, {speed.lower()} stations<br>{label}: %{{x:.0f}}%<extra></extra>')
        for row, value in zip(rows, part['yes']):           # inside the blue bar if there is room, otherwise next to it
            inside = value >= 40
            fig.add_annotation(row=1, col=col, x=value, y=row, text=f'{value:.0f}%', showarrow=False, xanchor='right' if inside else 'left',
                               xshift=-3 if inside else 3, font=dict(color='white' if inside else TEXT, size=13))
        fig.add_annotation(row=1, col=col, x=0, y=-0.6, yanchor='bottom', xanchor='left', text=f'<b>{speed}</b>', showarrow=False, font_size=15)
    clean_style(fig, 90 + 36 * len(order))
    fig.update_layout(barmode='stack')
    fig.update_xaxes(visible=False, range=[0, 100])
    fig.update_yaxes(range=[len(order) - 0.5, -1.3], tickvals=rows, ticktext=names[order].tolist(), ticks='outside', ticklen=6, tickcolor='white')
    st.plotly_chart(fig, theme=None, config={'displayModeBar': False}, key='places')
    st.caption('Shares of all stations, so a place with many unknown stations could be better than it looks. '
               'A station without card payment can still offer an app, a charging card or a QR code.')
