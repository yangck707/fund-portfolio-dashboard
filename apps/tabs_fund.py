import dash
import dash_auth

from dash import dash_table
from dash_table.Format import Format, Scheme
from dash import dcc
from dash import html
from dash.dependencies import Input, Output
import dash_bootstrap_components as dbc
from dash_bootstrap_templates import load_figure_template

load_figure_template('bootstrap')
template='bootstrap'

# from app import app, DATABASE_URI
from app import app
from .utils import navbar
from .database import df_fund, df_initial, df_topup
from .functions import client_returns

from datetime import datetime
import pathlib
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from flask_sqlalchemy import SQLAlchemy
from flask import Flask
import sqlalchemy as db

pd.options.mode.chained_assignment = None

fund_names = ['CP Global Alpha Fund', 'CPS-Master Private Fund', 'CP Multi-Strategy Fund', 'CP Global Tactical Income Fund']
fund_names_code = ['cp_alpha', 'cp_master', 'multi', 'tactical_income']
fund_dict = {i:j for i,j in zip(fund_names_code, fund_names)}

client_fund_layout = html.Div([
  dbc.Row([
    dbc.Col([
        dcc.Dropdown(
          id='client-list',
          clearable=False,
          options=[{'label':x, 'value':x} for x in sorted(client_returns['client'].unique())],
          value=sorted(client_returns['client'].unique())[0]
        ) 
    ], width=4)
  ])
])