from pydoc import classname
import dash

from dash import dcc
from dash import html
from dash.dependencies import Input, Output
import dash_bootstrap_components as dbc
from dash_bootstrap_templates import load_figure_template

from app import app
from .utils import navbar
from .currency import currency_layout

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


layout = html.Div([
  navbar,
  
  dbc.Container([
    html.Br(),
    html.Br(),

    html.H1("Investment Portfolio"),
    html.Hr(),

    html.Br(),
    html.Br(),

    html.Div([
      html.A([
        html.Img(
        src='/assets/titancore.png',
        style={
          'width':'100%'
        }
      ),  
      ], href='/cpalpha'),
    ], style={'textAlign':'center'}),

    html.Br(),
    html.Br(),

    html.Div([
      html.A([
        html.Img(
          src='/assets/bridgevision.png',
          style={
            'width':'100%'
          }
        ),
      ], href='/cpmaster'),
    ], style={'textAlign':'center'}),

    html.Br(),
    html.Br(),

    html.Div([
      html.A([
        html.Img(
          src='/assets/pendulumstone.png',
          style={
            'width':'100%'
          }
        ),
      ], href='/multistrategy'),
    ], style={'textAlign':'center'}),

    html.Br(),
    html.Br(),
    html.Br(),

    currency_layout,

    html.H1("Global Market Commentary"),
    html.Hr(),
    html.Br(),
    html.P("Investors feel calm with preliminary findings on Omicron's severity and vaccine effectiveness, despite its rapid spread in Europe and the US. The global recovery's overall impact is expected to remain largely unchanged, despite challenges posed by stricter containment measures and holiday flight cancellations."),    
    html.P("Despite high transmission rates, deaths have not significantly increased, which is a positive point to emphasize. Risk assets are successfully managing the Federal Reserve's more assertive approach. However, investor confidence in the credibility and responsiveness of central banks may undergo further scrutiny, especially following the Bank of England's unexpected interest rate hike."),
    html.P("Higher short-term Treasury yields, bolstering the Dollar, continue to anticipate an earlier rate hike (potentially in March). While the recent ascent has moderated, a robust US growth forecast is projected to eventually lift long-term yields. The Dollar's trajectory hinges on the relative economic outlook of the US versus other countries, alongside the Fed's dedication to expedite policy normalization in response to persistent inflation."),
    html.P("In the short term, the Dollar can remain strong as long as the Fed continues to lead the current tightening cycle. Low-yielding currencies like the Euro and the Japanese Yen are once again favored for funding carry trades in the forex market, as their central banks are unable to normalize policy early."),
    html.P('Currently, the prevailing sentiment is cautious, and it is expected to remain so until there is tangible improvement in leading cyclical indicators and a decline in the Dollar, which will likely occur once the Fed initiates rate hikes.'),
    html.Br(),
    html.Br(),
    html.Br(),
    html.H1('Investment Philosophy'),
    html.Hr(),
    html.Br(),
    html.Br(),
    html.Div([
      html.Img(
        src='/assets/philosophy.jpg',
        style={
          'width':'100%'
        }
      ),  
    ], style={'textAlign':'center'}),
    html.Br(),
    html.Br(),
  ])  
])
