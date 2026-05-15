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

df = client_returns.copy()

