from distutils.log import debug
import dash

import os
from os import path
from dash import dcc
from dash import html
import dash_bootstrap_components as dbc
from dash.dependencies import Input, Output

# from dash_extensions import Download

from app import app
# from app import application
from app import server

from apps import home, cpalpha, cpmaster, multi, customer, summary

app.layout = html.Div([
  dcc.Location(id='url', refresh=False),
  html.Div(id='page-content', children=[])
])

@app.callback(
  Output('page-content', 'children'),
  [Input('url', 'pathname')]
)

def display_page(pathname):
  if pathname == '/':
    return home.layout
  elif pathname == '/cpalpha':
    return cpalpha.layout
  elif pathname == '/cpmaster':
    return cpmaster.layout
  elif pathname == '/multistrategy':
    return multi.layout
  elif pathname == '/customer':
    customer.layout = customer.serve_layout()
    return customer.layout
  elif pathname == '/summary':
    summary.layout = summary.serve_layout()
    return summary.layout

if __name__ == '__main__':
  app.run(debug=True)
