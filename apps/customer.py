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

from app import app
from .utils import navbar
from .database import inception_worksheet, topup_worksheet, fund_worksheet

import math
from datetime import datetime
from dateutil import relativedelta
import pathlib
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from flask_sqlalchemy import SQLAlchemy
from flask import Flask
import sqlalchemy as db

# from .database import df_fund, df_initial, df_topup

def serve_layout():
  df_initial = pd.DataFrame(inception_worksheet.get_all_records())
  df_initial['inception_date'] = pd.to_datetime(df_initial['inception_date'])
  df_initial['fund'] = df_initial['fund'].apply(lambda x: x.replace(' ', '_'))

  df_topup = pd.DataFrame(topup_worksheet.get_all_records())
  df_topup['top_up_date'] = pd.to_datetime(df_topup['top_up_date'])
  df_topup['fund'] = df_topup['fund'].apply(lambda x: x.replace(' ', '_'))

  df_fund = pd.DataFrame(fund_worksheet.get_all_records())
  df_fund['date'] = pd.to_datetime(df_fund['date'])

  df_dict = {'initial':df_initial.to_dict('records'), 'topup':df_topup.to_dict('records'), 'fund':df_fund.to_dict('records')}


  # ---------------------------------------------------------------------------------------------
  # FROM FUNCTIONS.PY
  # ---------------------------------------------------------------------------------------------

  pd.options.mode.chained_assignment = None

  for i in df_fund.columns[1:]:
    df_fund[i] = df_fund[i].apply(lambda x: float(x))

  # 1. Check if all fields have information

  def client_eligibility(df):
    # if there is any null field, return False
    if df.isna().values.any():
      return False
      
    elif df['fund'].values.tolist()[0] == 'tactical_income':
      return False

    elif df['inception_date'].dt.year.values.tolist()[0] > 2021:
      return False

    else:
      return True


  def filter_clients(customername, current_fund):
    # filtering df based on selected client name and fund invested.
    filtered_df = df_initial[(df_initial['client_name'] == customername) & (df_initial['fund'] == current_fund)]  

    # if current selection doesn't fails client_eligibility() function, None will be returned(None values will be dropped in the following for loop)
    # else retain current selection
    if not client_eligibility(filtered_df):
      pass
    
    else:
      row = filtered_df.values.tolist()[0]
      return row


  filtered_clients = []

  for name, fund in zip(df_initial['client_name'], df_initial['fund']):
    # dropping None values that was produced from get_returns() function.
    if filter_clients(name, fund) is not None:
      filtered_clients.append(filter_clients(name, fund))
      
    else:
      pass

  filtered_clients = pd.DataFrame(filtered_clients, columns=df_initial.columns)
  filtered_clients

  def get_returns(customername, current_fund):
    df_topup_2021 = df_topup[df_topup['top_up_date'].dt.year < 2022]
    df = df_fund[['date', current_fund]].set_index('date')
    
    filtered_df = filtered_clients[(filtered_clients['client_name'] == customername) & (filtered_clients['fund'] == current_fund)]
    incep_date = filtered_df['inception_date'].iloc[0]
    # incep_date = filtered_df['inception_date'].iloc[0].strftime('%B %Y')
    incep_amount = float(filtered_df['inception_amount'].iloc[0])

    if df_topup_2021.client_name.isin([customername]).any() & df_topup_2021[df_topup_2021['client_name'] == customername].fund.isin([current_fund]).any():
      topupdate = list(df_topup_2021[(df_topup_2021['client_name'] == customername) & (df_topup_2021['fund'] == current_fund)]['top_up_date'])
      topupamount = list(df_topup_2021[(df_topup_2021['client_name'] == customername) & (df_topup_2021['fund'] == current_fund)]['top_up_amount'])
      df.loc[incep_date, customername] = incep_amount
      df.loc[topupdate, customername] = topupamount

    else:
      df.loc[incep_date, customername] = incep_amount
    
    df = df.fillna(0)
    dfcum = df.loc[incep_date: ,:]
    dfcum.loc[:,'cumulative_return'] = ((1+dfcum[current_fund].iloc[1:].apply(lambda x: x/100)).cumprod() - 1)*100

    dfcum = dfcum.rename(columns={customername:'customer', current_fund:'monthly_return'})

    dfcum['growth'] = 0
    growth = 0

    dfcum = dfcum.reset_index()
    dfcum['customer'] = dfcum['customer'].apply(lambda x: float(x))

    for i in dfcum.itertuples():
      if growth == 0:
        growth = growth + i.customer 
        # growth = growth * (1 + i.monthly_return/100)
        dfcum.loc[i.Index, 'growth'] = growth
      else:
        growth = growth + i.customer 
        growth = growth * (1 + i.monthly_return/100)
        dfcum.loc[i.Index, 'growth'] = growth
        
    dfcum['title date'] = dfcum['date'].apply(lambda x: x.strftime('%b %Y'))

    total_invested = dfcum['customer'].sum()
    portfolio_total = round(dfcum['growth'].iloc[-1],0)
    total_returns = portfolio_total - total_invested
    pct_return = round((portfolio_total-total_invested)/total_invested*100, 2)
    client_details = [customername, current_fund, incep_date, total_invested, portfolio_total, total_returns, pct_return]

    return client_details

  client_returns = []

  for name, fund in zip(filtered_clients['client_name'], filtered_clients['fund']):
    client_returns.append(get_returns(name, fund))  

  client_returns = pd.DataFrame(client_returns, columns=['client', 'fund', 'inception_date', 'total_invested', 'portfolio_total', 'total_returns', 'pct_return_%'])

  client_returns.loc[:,'end_date'] = df_fund.date.dt.to_period('M').astype('int').iloc[-1]
  client_returns.loc[:, 'months'] = client_returns['end_date'] - client_returns['inception_date'].dt.to_period('M').astype('int')
  client_returns.drop('end_date', axis=1)
  client_returns.loc[:, 'years'] = client_returns['months'].apply(lambda x: round(x/12, 1))
  client_returns = client_returns[['client', 'fund', 'inception_date', 'months', 'years', 'total_invested', 'portfolio_total', 'total_returns', 'pct_return_%']]
  client_returns = client_returns.sort_values('client')

  total_investment = client_returns['total_invested'].sum()
  total_investment = "{:,.0f}".format(total_investment)

  total_earnings = client_returns['total_returns'].sum()
  total_earnings = "{:,.0f}".format(total_earnings)

  avg_earnings = round(client_returns['total_returns'].mean(),0)
  avg_earnings = "{:,.0f}".format(avg_earnings)

  avg_pct_returns = round(client_returns['pct_return_%'].mean(),0)
  avg_pct_returns = "{:.0f}".format(avg_pct_returns)

  client_returns_dict = client_returns.to_dict('records')

  # ---------------------------------------------------------------------------------------------
  # FROM FUNCTIONS.PY (END)
  # ---------------------------------------------------------------------------------------------

  # ---------------------------------------------------------------------------------------------
  # FROM TABS_CLIENT.PY
  # ---------------------------------------------------------------------------------------------

  ch = '#3e4659'
  cb = '#f7f2e9'
  chfontcolor = 'white'
  cbfontcolor = 'dark'

  fund_names = ['TITANCORE FUND', 'BRIDGEVISION FUND', 'PENDULUMSTONE FUND']
  fund_names_code = ['titancore', 'bridgevision', 'pendulumstone']
  fund_dict = {i:j for i,j in zip(fund_names_code, fund_names)}


  customer2_page_layout = html.Div([
    dcc.Store(id='invested-funds'),
    dcc.Store(id='dataframes', data=df_dict),
    dcc.Store(id='client-returns', data=client_returns_dict),
    dcc.Store(id='fund-dict', data=fund_dict),
    navbar,
    html.Br(),
    dbc.Container([
      html.H2('client information'),
      html.Div(html.Hr(), style={'border':'none', 'box-shadow': '5px 5px 5px lightgrey'}),
      dbc.Row([
        dbc.Col([
            dcc.Dropdown(
              id='selected-client',
              clearable=False,
              options=[{'label':x, 'value':x} for x in sorted(client_returns['client'].unique())],
              value=sorted(client_returns['client'].unique())[0],
              style={'border':'none', 'box-shadow': '5px 5px 5px lightgrey'}
            ) 
        ], width=5)
      ]),

      html.Br(),

      dbc.Row([
        dbc.Col([
          dbc.Card([
            dbc.CardHeader('CLIENT DETAILS', style={'background':ch, 'color':chfontcolor,}),
            dbc.CardBody([
              html.Div(id='client-details')
            # ], style={'background':cb, 'color':cbfontcolor}),
            ], ),
            
          ], style={'border':'none', 'box-shadow': '5px 5px 5px lightgrey'})
        ], width=5),
      ]),

      html.Br(),

      dbc.Row([
        dbc.Col([
          dbc.Card([
            
            dbc.CardHeader('INVESTED FUNDS', style={'background':ch, 'color':chfontcolor,}),
            dbc.CardBody([
              html.Div(id='client-invested-funds')
            # ], style={'background':cb, 'color':cbfontcolor}),
            ], ),
          ], style={'border':'none', 'box-shadow': '5px 5px 5px lightgrey'})
        ], width=5),
      ]),

      html.Br(),
      html.Br(),
      html.Br(),
      html.Br(),
      html.H2('portfolio statistics'),
      html.Div(html.Hr(), style={'border':'none', 'box-shadow': '5px 5px 5px lightgrey'}),

      html.Div(id='portfolio-information')
    ])
  ])

  return customer2_page_layout

layout = serve_layout

@app.callback(
  Output('invested-funds', 'data'),
  Output('client-details', 'children'),
  Output('client-invested-funds', 'children'),
  Input('selected-client', 'value'),
  Input('dataframes', 'data'),
  Input('client-returns', 'data'),
  Input('fund-dict', 'data'),
)

def client_general_information(name_of_client, dataframe, clientreturns, funddict):
  df_initial = pd.DataFrame(dataframe['initial'])
  df_initial['inception_date'] = pd.to_datetime(df_initial['inception_date'])

  df_topup = pd.DataFrame(dataframe['topup'])
  df_topup['top_up_date'] = pd.to_datetime(df_topup['top_up_date'])

  df_fund = pd.DataFrame(dataframe['fund'])
  df_fund['date'] = pd.to_datetime(df_fund['date'])  

  client_returns = pd.DataFrame(clientreturns)

  fund_dict = funddict

  df = pd.DataFrame({'desc':['Client ID:', 'Client name:', 'Member since:', 'No. of invested funds:'], 'details':[np.NaN, np.NaN, np.NaN, np.NaN]})
  client_id = str(df_initial[df_initial['client_name'] == name_of_client]['client_id'].values[0])
  joined_date = df_initial.query('client_name == @name_of_client')['inception_date'].sort_values().iloc[0].strftime('%B %Y')
  no_of_funds = df_initial.query('client_name == @name_of_client')['fund'].count()

  df = df.set_index('desc')
  df.loc['Client ID:', 'details'] = client_id
  df.loc['Client name:', 'details'] = name_of_client
  df.loc['Member since:', 'details'] = joined_date
  df.loc['No. of invested funds:', 'details'] = no_of_funds
  df = df.reset_index()

  client_table = dash_table.DataTable(
    data=df.to_dict('records'),
    columns=[{'name':i, 'id':i} for i in df.columns],
    style_as_list_view=True,
    style_cell={
      'font_family': 'Helvetica',
      'padding':'10px',
      'textAlign':'left'
    },
    style_cell_conditional=[
              {'if':{'column_id':'desc'},
              'minWidth':'225px',
              'width':'225px',
              'maxWidth':'225px',
              # 'textAlign':'left',
              'fontWeight':'bold',
              },
            ],
    style_data_conditional=[
              {
                'if':{'row_index':'odd'},
                'backgroundColor':'#f1f2f2',
              }
            ],
    style_header={'display':'none'},
    css=[
    {
      'selector': 'tr:first-child',
      'rule': 'display: none',
    },
  ],
  )

  client_portfolio = client_returns[client_returns['client'] == name_of_client]['fund']

  client_portfolio = pd.Series(client_portfolio.unique())
  client_portfolio = sorted(client_portfolio.map(fund_dict))

  dff = pd.DataFrame({'fund':client_portfolio})
  dff['idx'] = dff.index + 1
  dff = dff[['idx', 'fund']]
  dff['idx'] = dff['idx'].apply(lambda x: str(x)+".")

  fund_table = dash_table.DataTable(
    data=dff.to_dict('records'),
    columns=[{'name':i, 'id':i} for i in dff.columns],
    style_as_list_view=True,
    style_cell={
      'font_family': 'Helvetica',
      'padding':'10px',
      'textAlign':'left',
      'fontWeight':'bold',
    },
    style_cell_conditional=[
              {'if':{'column_id':'idx'},
              'minWidth':'35px',
              'width':'35px',
              'maxWidth':'35px',
              },
            ],
    style_data_conditional=[
              {
                'if':{'row_index':'odd'},
                'backgroundColor':'#f1f2f2',
              }
            ],
    style_header={'display':'none'},
    css=[
    {
      'selector': 'tr:first-child',
      'rule': 'display: none',
    },
  ],
  )


  return client_portfolio, client_table, fund_table

@app.callback(
  Output('portfolio-information', 'children'),
  Input('selected-client', 'value'),
  Input('invested-funds', 'data'),
  Input('dataframes', 'data'),
  Input('fund-dict', 'data'),
)

def client_portfolio_information(name_of_client, name_of_portfolio, dataframe, funddict):
  df_initial = pd.DataFrame(dataframe['initial'])
  df_initial['inception_date'] = pd.to_datetime(df_initial['inception_date'])

  df_topup = pd.DataFrame(dataframe['topup'])
  df_topup['top_up_date'] = pd.to_datetime(df_topup['top_up_date'])

  df_fund = pd.DataFrame(dataframe['fund'])
  df_fund['date'] = pd.to_datetime(df_fund['date'])  

  fund_dict = funddict


  lst = []
  for fund in name_of_portfolio:
    client_portfolio = {fund_dict[i]:i for i in fund_dict.keys()}[fund]

    df_initial_copy = df_initial.copy()
    df_topup_copy = df_topup.copy()

    filtered_df = df_initial_copy[(df_initial_copy['client_name'] == name_of_client) & (df_initial_copy['fund'] == client_portfolio)]

    incep_amount = float(filtered_df['inception_amount'].iloc[0])
    incep_date = filtered_df['inception_date'].iloc[0].strftime('%B %Y')

    df = df_fund[['date', client_portfolio]].set_index('date')


    if df_topup_copy.client_name.isin([name_of_client]).any() & df_topup_copy[df_topup_copy['client_name'] == name_of_client].fund.isin([client_portfolio]).any():
      topupdate = list(df_topup_copy[(df_topup_copy['client_name'] == name_of_client) & (df_topup_copy['fund'] == client_portfolio)]['top_up_date'])
      topupamount = list(df_topup_copy[(df_topup_copy['client_name'] == name_of_client) & (df_topup_copy['fund'] == client_portfolio)]['top_up_amount'])

      # filtering out top up dates that are not currently reflected in the fund portfolio (monthly returns data only until end of 2021; top ups in 2022 will be removed)
      
      topupinfo = list(zip(topupdate, topupamount))
      topupinfo = [(date, amount) for date, amount in topupinfo if date.year < 2022]
      topupdate = [date for date, amount in topupinfo]
      topupamount = [amount for date, amount in topupinfo]

      df.loc[incep_date, name_of_client] = incep_amount
      df.loc[topupdate, name_of_client] = topupamount

      topupstatus = True

    else:
      df.loc[incep_date, name_of_client] = incep_amount
      topupstatus = False
    
    if topupstatus:
      topupdf = df_topup_copy[(df_topup_copy['client_name'] == name_of_client) & (df_topup_copy['fund'] == client_portfolio)][['top_up_date', 'top_up_amount']]
      topupdf.columns = ['Top Up Date', 'Top Up Amount']
      topupdf['Top Up Date'] = topupdf['Top Up Date'].apply(lambda x: x.strftime('%B %Y'))
      topupdf['Top Up Amount'] = topupdf['Top Up Amount'].apply(lambda x:"$ "+"{:,.0f}".format(x))
      topuptable = html.Div([
        dash_table.DataTable(
          data=topupdf.to_dict('records'),
          columns=[{'name':i, 'id':i} for i in topupdf.columns],
          style_as_list_view=True,
          style_cell={
            'font_family': 'Helvetica',
            'padding':'10px',
            'textAlign':'left',
            # 'minWidth':'30px',
            # 'width':'30px',
            # 'maxWidth':'30px',
          },
          style_cell_conditional=[
              {'if':{'column_id':'Top Up Date'},
              'minWidth':'300px',
              'width':'300px',
              'maxWidth':'300px',
              # 'textAlign':'left',
              'fontWeight':'bold',
              },
            ],
          style_header={
            # 'backgroundColor':'#dcdbe1',
            'fontWeight':'bold',
          },
        )
      ])
    else:
      topuptable = html.Div('No top up information.')


    df = df.fillna(0)
    dfcum = df.loc[incep_date: ,:]
    dfcum.loc[:,'cumulative_return'] = ((1+dfcum[client_portfolio].iloc[1:].apply(lambda x: x/100)).cumprod() - 1)*100

    dfcum = dfcum.rename(columns={name_of_client:'customer', client_portfolio:'monthly_return'})

    dfcum['growth'] = 0
    growth = 0

    dfcum = dfcum.reset_index()
    # dfcum['customer'] = dfcum['customer'].apply(lambda x: float(x))

    for i in dfcum.itertuples():
      if growth == 0:
        growth = float(growth) + float(i.customer)
        # growth = growth * (1 + i.monthly_return/100)
        dfcum.loc[i.Index, 'growth'] = growth
      else:
        growth = float(growth) + float(i.customer )
        growth = float(growth) * float(1 + i.monthly_return/100)
        dfcum.loc[i.Index, 'growth'] = growth
    
    dfcum['title date'] = dfcum['date'].apply(lambda x: x.strftime('%b %Y'))

    current_returns = dfcum['growth'].iloc[-1]
    current_returns_pct = dfcum['cumulative_return'].iloc[-1]

    fig = go.Figure(
      go.Scatter(
        x=dfcum.date,
        y=dfcum['growth'],
        mode='lines',
        name='Amount',
        customdata=dfcum['title date'],
        marker_color='silver'
      )
    )

    fig.add_trace(
      go.Indicator(
        mode = "number+delta",
        value = dfcum['growth'].iloc[-1],
        number={
              'prefix': "$ ",
              'valueformat':",.0f",
              'font':{
                'size':50
              }
            },
        delta = {
          'reference': dfcum['growth'].iloc[0],
          'relative': True,
          'valueformat': '.1%',
          'font':{
                'size':25
              }
        },
        domain = {'x': [0, 1], 'y': [0, 1]}
      )
    )

    scatter_plot_color = '#f5f7fa'

    fig.update_layout(
      plot_bgcolor=scatter_plot_color,
      paper_bgcolor=scatter_plot_color,
      hovermode='x unified',
      title=f"Portfolio Growth For: <b>{fund}</b>",
      xaxis_title=None,
      yaxis_title='Amount ($)',
      yaxis_tickformat=',.0f',
      xaxis=dict(showgrid=False),
      yaxis=dict(showgrid=False),
      template=template,
      margin=dict(
        l=125,
        r=80,
        b=80,
        pad=20
      )
    )

    # fig.update_traces(
    #   hovertemplate='$ %{y}',
    #   # line_color='dimgray'
    # )

# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------

    row_names = [
      'Inception date:',
      'Inception amount:',
      'Current portfolio amount:',
      'Portfolio returns:',
      'Invested duration:'
    ]
    row_details = [np.NaN]*(len(row_names))

    portfolio_df = pd.DataFrame({'desc':row_names, 'details':row_details})

    

    portfolio_df = portfolio_df.set_index('desc')
    portfolio_df.loc['Inception date:', 'details'] = incep_date
    portfolio_df.loc['Inception amount:', 'details'] = "$ {:,.0f}".format(incep_amount)
    portfolio_df.loc['Current portfolio amount:', 'details'] = "$ {:,.0f}".format(current_returns)
    if current_returns_pct > 0:
      current_returns_pct = "+"+str(round(current_returns_pct,1))+"%"
    else:
      current_returns_pct = "-"+str(round(current_returns_pct,1))+"%"
      

    portfolio_df.loc['Portfolio returns:', 'details'] = current_returns_pct

    end_date = dfcum['date'].iloc[-1]
    start_date = dfcum['date'].iloc[0]

    delta = relativedelta.relativedelta(end_date, start_date)

    if delta.years == 0:
      duration = f'{delta.months} months'
    elif delta.months == 0 and delta.years == 1:
      duration = f'{delta.years} year'
    elif delta.months == 0 and delta.years > 1:
      duration = f'{delta.years} years'
    elif delta.months == 1 and delta.years > 1:
      duration = f'{delta.years} years, {delta.months} month'
    elif delta.months > 1 and delta.years == 1:
      duration = f'{delta.years} year, {delta.months} months'
    else:
      duration = f'{delta.years} years, {delta.months} months'

    duration

    portfolio_df.loc['Invested duration:', 'details'] = duration

    portfolio_df = portfolio_df.reset_index()


    fund_table = dash_table.DataTable(
    data=portfolio_df.to_dict('records'),
    columns=[{'name':i, 'id':i} for i in portfolio_df.columns],
    style_as_list_view=True,
    style_cell={
      'font_family': 'Helvetica',
      'padding':'10px',
      'textAlign':'left',
      # 'fontWeight':'bold',
    },
    style_cell_conditional=[
              {'if':{'column_id':'desc'},
              'minWidth':'300px',
              'width':'300px',
              'maxWidth':'300px',
              # 'textAlign':'left',
              'fontWeight':'bold',
              },
            ],
    style_data_conditional=[
              {
                'if':{'row_index':'odd'},
                'backgroundColor':'#f1f2f2',
              }
            ],
    style_header={'display':'none'},
    css=[
    {
      'selector': 'tr:first-child',
      'rule': 'display: none',
    },
  ],
  )


# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------

    lst.append(
      html.Div([
        dbc.Row([
          dbc.Col([
            dbc.Row(
              dbc.Card([
                
                # dbc.CardHeader(fund.upper(), style={'background':ch, 'color':chfontcolor,}),
                dbc.CardHeader(fund.upper(), style={'background':'#3e4659', 'color':'white',}),
                dbc.CardBody([
                  fund_table
                ], ),
              ], style={'border':'none', 'box-shadow': '5px 5px 5px lightgrey'})
            ),

            dbc.Row([
              dbc.Card([
              
                # dbc.CardHeader('TOP UP HISTORY', style={'background':'#6b7787', 'color':chfontcolor,}),
                dbc.CardHeader('TOP UP HISTORY', style={'background':'#6b7787', 'color':'white',}),
                dbc.CardBody([
                  topuptable
                ], ),
              ], style={'border':'none', 'box-shadow': '5px 5px 5px lightgrey', 'height':'250px'})
            ])
          ], width=6),
          dbc.Col([
            dcc.Graph(
              config={'displayModeBar': False},
              id='portfolio-graph',
              figure=fig,
              style={'height': '425px'},
            )
          ], width=6, style={'border':'none', 'box-shadow': '5px 5px 5px lightgrey', 'background':scatter_plot_color})
        ]),

        html.Br(),
        html.Br(),
      ])
    )

  return lst

# ---------------------------------------------------------------------------------------------
# FROM TABS_CLIENT.PY (END)
# ---------------------------------------------------------------------------------------------