# Page 2: who runs the stations in one district, and does it depend on one company? (Questions 4, 6 and 8 of the notebook)
import numpy as np
import plotly.graph_objects as go
import streamlit as st

from utils import BLUE, TEXT, clean_style, load_districts, operator_points, pick_district, short_name

districts = load_districts()

# ---- Filters
code = pick_district(districts)
name = districts.loc[code, 'name']
speed = st.sidebar.radio('Charging speed', ['All', 'Normal', 'Fast', 'Very fast'],
                         help='Normal: up to 22 kW. Fast: more than 22 kW. Very fast: 150 kW or more.')
kind = 'charging points' if speed == 'All' else f'{speed.lower()} charging points'

# ---- Shares of every operator, in every district and in Germany
points = operator_points(speed)
by_district = points.groupby('district_code')
share = points / by_district.transform('sum') * 100
germany = points.groupby('operator').sum() / points.sum() * 100

here = share.loc[code].sort_values(ascending=False)
all_districts = districts[['name', 'is_city']].assign(
    largest=share.groupby('district_code').max(),
    operators=by_district.size(),
    top3=share.groupby('district_code').nlargest(3).groupby(level=0).sum())
typical = all_districts[['largest', 'operators', 'top3']].median()
now = all_districts.loc[code]

# ---- Headline: the largest operator, or all of them if several share the first place
st.title('Who runs the stations near you?')
leaders = here[np.isclose(here, here.iloc[0])].index
if len(leaders) == 1:
    headline = f'{short_name(leaders[0])} runs {here.iloc[0]:.0f}% of the {kind} in {name}'
elif len(leaders) == 2:
    headline = f'{short_name(leaders[0])} and {short_name(leaders[1])} each run {here.iloc[0]:.0f}% of the {kind} in {name}'
else:
    headline = f'{len(leaders)} operators share the first place in {name}, each with {here.iloc[0]:.0f}% of the {kind}'
st.subheader(headline)
if any(o.startswith(('Audi AG', 'Volkswagen', 'Mercedes', 'Daimler', 'BMW AG', 'Robert Bosch')) for o in leaders):
    st.caption('This company makes cars or car parts, so some of its stations may be meant for its own staff or visitors. The register does not say this clearly.')

rank = int((all_districts['largest'] > now['largest'] + 1e-9).sum()) + 1
grey = dict(delta_color='off', delta_arrow='off', border=True)
c1, c2, c3, c4 = st.columns(4)
c1.metric('Share of the largest operator', f'{now["largest"]:.0f}%', f'typical district: {typical["largest"]:.0f}%', **grey)
c2.metric('Three largest together', f'{now["top3"]:.0f}%', f'typical district: {typical["top3"]:.0f}%', **grey)
c3.metric('Number of operators', f'{now["operators"]:,.0f}', f'typical district: {typical["operators"]:.0f}', **grey)
c4.metric('Rank for dependence', f'{rank} of {len(all_districts)}', 'All districts', **grey,
          help='Rank 1: the district where one single operator has the highest share of the points.')

left, right = st.columns(2, gap='large')

# ---- Chart 1: the largest operators here, compared with Germany
with left:
    top = here.head(10)
    title = 'The ten largest operators' if len(here) > 10 else 'All operators'
    st.markdown(f'**{title} in {name}**  \n:gray[Share of the {kind}. The dark line shows the share] '
                ':gray[of the same company in all of Germany]')
    rows, counts = list(range(len(top))), points.loc[code][top.index]
    fig = go.Figure()
    fig.add_bar(x=top, y=rows, orientation='h', width=0.68, marker_color=[BLUE if o in leaders else '#C3CACE' for o in top.index],
                customdata=list(zip(top.index, counts, germany[top.index])),
                hovertemplate='<b>%{customdata[0]}</b><br>%{customdata[1]:,} points, %{x:.1f}% here<br>%{customdata[2]:.1f}% in all of Germany<extra></extra>')
    for row, operator in zip(rows, top.index):
        # The number stands to the right of the bar and of the dark line
        fig.add_annotation(x=max(top[operator], germany[operator]), y=row, text=f'{top[operator]:.0f}%' if top[operator] >= 0.95 else '<1%',
                           xanchor='left', xshift=5, showarrow=False, font=dict(size=13, color=TEXT))
        fig.add_shape(type='line', x0=germany[operator], x1=germany[operator], y0=row - 0.42, y1=row + 0.42, line=dict(color=TEXT, width=3))
    clean_style(fig, 460)
    fig.update_xaxes(visible=False, range=[0, max(top.iloc[0], germany[top.index].max()) * 1.4])
    fig.update_yaxes(range=[len(top) - 0.4 if len(top) > 5 else 5.6, -0.6], tickvals=rows, ticktext=[short_name(o, 24) for o in top.index],
                     ticks='outside', ticklen=6, tickcolor='white')
    st.plotly_chart(fig, theme=None, config={'displayModeBar': False}, key='operators')
    if len(here) > 10:
        st.caption(f'The other {len(here) - 10} operators together have {here.iloc[10:].sum():.0f}%. '
                   'Companies with several legal names are counted separately.')

# ---- Chart 2: how much does each district depend on its largest operator?
with right:
    median = all_districts.groupby('is_city')['largest'].median()
    if median[True] - median[False] >= 5:
        message = 'Cities usually depend more on one operator than rural districts'
    else:
        message = f'For {kind}, cities and rural districts depend almost equally on one operator'
    st.markdown(f'**{message}**  \n:gray[Each dot is one district.] :blue[**{name}**] :gray[against the others, share of the largest operator]')
    fig = go.Figure()
    spread = np.random.default_rng(1).uniform(-0.3, 0.3, len(all_districts))          # moves dots up or down so that they do not overlap
    for row, is_city in enumerate([True, False]):
        part = all_districts['is_city'] == is_city
        others = part & (all_districts.index != code)
        fig.add_scatter(x=all_districts.loc[others, 'largest'], y=row + spread[others], text=all_districts.loc[others, 'name'], mode='markers',
                        marker=dict(color='#B4BCC1', size=8, opacity=0.65), hovertemplate='<b>%{text}</b><br>largest operator: %{x:.0f}%<extra></extra>')
        fig.add_shape(type='line', x0=median[is_city], x1=median[is_city], y0=row - 0.36, y1=row + 0.36, line=dict(color=TEXT, width=3))
        fig.add_annotation(x=median[is_city], y=row - 0.36, yanchor='bottom', text=f'typical: {median[is_city]:.0f}%', showarrow=False,
                           font=dict(size=13, color=TEXT))
    row, on_right = 0 if now['is_city'] else 1, now['largest'] > 50
    fig.add_scatter(x=[now['largest']], y=[row], mode='markers', marker=dict(color=BLUE, size=16, line=dict(color='white', width=2)),
                    hovertemplate=f'<b>{name}</b><br>largest operator: %{{x:.0f}}%<extra></extra>')
    fig.add_annotation(x=now['largest'], y=row, text=f'<b>{name}</b>', showarrow=False, bgcolor='rgba(255,255,255,0.8)',
                       xanchor='right' if on_right else 'left', xshift=-12 if on_right else 12, font=dict(color=BLUE, size=14))
    clean_style(fig, 460)
    fig.update_xaxes(range=[0, 88], tickvals=[0, 20, 40, 60, 80], ticktext=['0%', '20%', '40%', '60%', '80%'],
                     title=dict(text='Share of the largest operator', font_size=14))
    fig.update_yaxes(range=[1.5, -0.6], tickvals=[0, 1], ticktext=['Cities', 'Rural<br>districts'])
    st.plotly_chart(fig, theme=None, config={'displayModeBar': False}, key='dependence')
