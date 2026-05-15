from pydoc import classname
import dash

from dash import dcc
from dash import html
from dash.dependencies import Input, Output
import dash_bootstrap_components as dbc
from dash_bootstrap_templates import load_figure_template

from app import app, DATABASE_URI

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

import requests

pd.options.mode.chained_assignment = None

import gspread
from oauth2client.service_account import ServiceAccountCredentials

scope = [
  'https://spreadsheets.google.com/feeds',
  'https://www.googleapis.com/auth/spreadsheets',
  'https://www.googleapis.com/auth/drive.file',
  'https://www.googleapis.com/auth/drive'
]

creds = ServiceAccountCredentials.from_json_keyfile_name('creds.json', scope)
client = gspread.authorize(creds)

inception_worksheet = client.open("portfolio data").worksheet("initial inception")
df_initial = pd.DataFrame(inception_worksheet.get_all_records())
df_initial['inception_date'] = pd.to_datetime(df_initial['inception_date'])
df_initial['fund'] = df_initial['fund'].apply(lambda x: x.replace(' ', '_'))

topup_worksheet = client.open("portfolio data").worksheet("top up")
df_topup = pd.DataFrame(topup_worksheet.get_all_records())
df_topup['top_up_date'] = pd.to_datetime(df_topup['top_up_date'])
df_topup['fund'] = df_topup['fund'].apply(lambda x: x.replace(' ', '_'))

fund_worksheet = client.open("portfolio data").worksheet("fund")
df_fund = pd.DataFrame(fund_worksheet.get_all_records())
df_fund['date'] = pd.to_datetime(df_fund['date'])

cur = requests.get('https://api.frankfurter.app/currencies').json()
currency_list = list(cur.values())
currency_list