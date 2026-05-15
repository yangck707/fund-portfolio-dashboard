from pydoc import classname
import dash

from dash import dcc
from dash import html
from dash.dependencies import Input, Output
import dash_bootstrap_components as dbc
from dash_bootstrap_templates import load_figure_template

from app import app
from .utils import navbar


from datetime import datetime
import pathlib
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import requests

from .database import cur, currency_list

pd.options.mode.chained_assignment = None

currency_layout = html.Div(
  [
    html.H1('Currency Exchange Rates'),
    html.Hr(),
    html.Br(),
    dbc.Row([
      dbc.Col([
        dbc.Col(
          dcc.Dropdown(
            id='selected-currency',
            options=[{'label':x, 'value':x} for x in currency_list],
            clearable=False,
            value='United States Dollar',
          ), width=6
        ),
        html.Br(),
        dbc.Col(
          dbc.InputGroup(
            [
              dbc.InputGroupText(html.Div(id='currency-short')),
              dbc.Input(type='number', id='amount', style={'background':'#f5f7fa'}),
            ]
          ),
        ),
        html.Br(),
        html.Div(dbc.Button('Swap Currencies', id='button')),
        html.Br(),
        html.Br(),

        dbc.Col([
          html.H6('convert to: '),
          dcc.Dropdown(
            id='selected-currency2',
            clearable=False,
            value='Malaysian Ringgit',
            options=[{'label':x, 'value':x} for x in currency_list],
          )
        ], width=6),
        html.Br(),
        dbc.Col(
          dbc.InputGroup(
            [
              dbc.InputGroupText(html.Div(id='currency-short2')),
              dbc.Input(type='number', id='amount2', disabled=True, style={'background':'#f5f7fa'}),
              # dbc.Input(type='number', id='amount2'),
            ]
          ),
        ),
        html.Br(),
        dcc.Loading(
          children=[
            html.Div(id='rate'),
          ],
          type='circle'
        )
      ], width=6),
      dbc.Col([
        dcc.Loading(
          children=[
            dcc.Graph(
              config={'displayModeBar': False},
              id='currency-graph',
              figure={},
            ),
          ],
          type='circle'
        )
      ],)
    ]),

    html.Br(),
    html.Br(),
    html.Br(),
  ]
)


@app.callback(
  Output('currency-short', 'children'),
  Input('selected-currency', 'value')
)

def get_currency(selected_currency):
  return [i for i, j in cur.items() if j == selected_currency][0]


@app.callback(
  Output('selected-currency', 'value'),
  Output('selected-currency2', 'value'),
  Input('button', 'n_clicks'),
  Input('selected-currency', 'value'),
  Input('selected-currency2', 'value'),
)

def get_currency(n_clicks, from_currency, to_currency):
  f_ = from_currency
  t_ = to_currency

  changed_id = [p['prop_id'] for p in dash.callback_context.triggered][0]

  if 'button' in changed_id:
    f_ = to_currency
    t_ = from_currency

  return f_, t_


@app.callback(
  Output('currency-short2', 'children'),
  Input('selected-currency2', 'value')
)

def get_currency(selected_currency):
  return [i for i, j in cur.items() if j == selected_currency][0]

@app.callback(
  Output('rate', 'children'),
  Output('currency-graph', 'figure'),
  Input('currency-short', 'children'),
  Input('currency-short2', 'children'),
  Input('selected-currency', 'value'),
  Input('selected-currency2', 'value'),
)

def exchange_rate(from_currency, to_currency, f, t):
  rate = requests.get(f'https://api.frankfurter.app/latest?from={from_currency}&to={to_currency}')
  rate = rate.json()
  rate = float(list(rate['rates'].values())[0])
  from_amount_f = "{:,.2f}".format(float(1))
  to_amount_f = "{:,.2f}".format(rate)

  exchange_rate = html.H5(f'{from_amount_f} {from_currency} = {to_amount_f} {to_currency}')

  rate_graph = requests.get(f'https://api.frankfurter.app/2000-01-01..?from={from_currency}&to={to_currency}').json()['rates']
  dates = list(rate_graph.keys())
  rates = [j[to_currency] for i, j in rate_graph.items()]

  df = pd.DataFrame({'date':dates, 'rate':rates})
  df['date'] = pd.to_datetime(df['date'])
  df['title date'] = df['date'].apply(lambda x: x.strftime('%d %b %Y'))

  if f == t:
    fig = {}
  else:
    fig = go.Figure(
      go.Scatter(
        x=df['date'],
        y=df['rate'],
        mode='lines',
        customdata=df['title date'],
        marker_color='#3e4659'
      )
    )

    fig.update_layout(
        hovermode='x unified',
        title=f"{from_currency} to {to_currency}",
        xaxis_title=None,
        yaxis_title='Exchange Rate',
        yaxis_tickformat='.2f',
        xaxis=dict(showgrid=False),
        # yaxis=dict(showgrid=False),
        # template=template,
        margin=dict(
          l=100,
          r=80,
          b=80,
          pad=20
        )
      )
  return exchange_rate, fig


@app.callback(
  Output('amount2', 'value'),
  Input('currency-short', 'children'),
  Input('currency-short2', 'children'),
  Input('amount', 'value')
)

def calculate_currency(from_currency, to_currency, from_amount):
  rate = requests.get(f'https://api.frankfurter.app/latest?from={from_currency}&to={to_currency}')
  rate = rate.json()
  rate = float(list(rate['rates'].values())[0])

  to_amount = round(from_amount*rate,2)

  return to_amount
