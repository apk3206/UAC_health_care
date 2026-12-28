"""Altair chart builders; missing dates explicitly break line paths."""
import altair as alt
import pandas as pd

PALETTE = ['#087f8c', '#3966c2', '#9b6bb3', '#d88724', '#c64756']


def time_series(table, x, series, ylabel, height=320):
    parts = []
    for label, column in series.items():
        part = table[[x, column]].rename(columns={x: 'Date', column: 'Value'}).copy()
        part['Series'] = label
        # Segments ensure no connection across unknown days even if Vega drops nulls.
        part['Segment'] = part['Value'].isna().cumsum().astype(str)
        parts.append(part)
    data = pd.concat(parts, ignore_index=True)
    chart = alt.Chart(data).mark_line(point=True, strokeWidth=2).encode(
        x=alt.X('Date:T', title=None),
        y=alt.Y('Value:Q', title=ylabel, scale=alt.Scale(zero=True)),
        color=alt.Color('Series:N', scale=alt.Scale(domain=list(series), range=PALETTE[:len(series)]),
                        legend=alt.Legend(orient='bottom'), title=None),
        detail='Segment:N',
        tooltip=[alt.Tooltip('Date:T', format='%d %b %Y'), 'Series:N', alt.Tooltip('Value:Q', format=',.2f')],
    ).properties(height=height)
    return chart


def net_chart(table, x, column):
    return alt.Chart(table).mark_bar().encode(
        x=alt.X(f'{x}:T', title=None), y=alt.Y(f'{column}:Q', title='Reported net intake (children)'),
        color=alt.condition(alt.datum[column] > 0, alt.value('#d88724'), alt.value('#087f8c')),
        tooltip=[alt.Tooltip(f'{x}:T', title='Period', format='%d %b %Y'),
                 alt.Tooltip(f'{column}:Q', title='Reported net intake', format=',.0f')],
    ).properties(height=270)


def pressure_chart(selected, periods, thresholds):
    observed = selected.loc[selected['is_reported']]
    points = alt.Chart(observed).mark_circle(size=28, opacity=.8).encode(
        x=alt.X('date:T', title=None), y=alt.Y('total_system_load:Q', title='Reported children under care'),
        color=alt.Color('pressure_level:N', title='Relative load',
                        scale=alt.Scale(domain=['Lower', 'Moderate', 'Elevated', 'High'],
                                        range=['#087f8c', '#3966c2', '#d88724', '#c64756']),
                        legend=alt.Legend(orient='bottom')),
        tooltip=[alt.Tooltip('date:T', title='Date'),
                 alt.Tooltip('total_system_load:Q', title='System load', format=',.0f'),
                 alt.Tooltip('pressure_level:N', title='Relative load')],
    )
    rules = alt.Chart(pd.DataFrame({'threshold': list(thresholds.values()), 'label': list(thresholds)})).mark_rule(
        strokeDash=[5, 5], color='#64748b', opacity=.6
    ).encode(y='threshold:Q', tooltip=['label:N', 'threshold:Q'])
    if periods.empty:
        return (points + rules).properties(height=300)
    spans = periods.copy()
    spans['shade_end'] = spans['visible_end'] + pd.Timedelta(days=1)
    bands = alt.Chart(spans).mark_rect(color='#d88724', opacity=.1).encode(
        x='visible_start:T', x2='shade_end:T',
        tooltip=[alt.Tooltip('qualifying_start:T', title='Full strain run begins'),
                 alt.Tooltip('qualifying_end:T', title='Full strain run ends')],
    )
    return (bands + points + rules).properties(height=300)
