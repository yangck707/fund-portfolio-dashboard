# from audioop import avg
import dash
import dash_auth

from dash import dash_table
from dash_table.Format import Format, Scheme
from dash import dcc
from dash import html
from dash.dependencies import Input, Output
import dash_bootstrap_components as dbc
from dash_bootstrap_templates import load_figure_template
from matplotlib.pyplot import ticklabel_format

load_figure_template('bootstrap')
template='bootstrap'

# from app import app, DATABASE_URI
from app import app
from .utils import navbar
from .database import inception_worksheet, topup_worksheet, fund_worksheet
from .database import df_fund, df_initial, df_topup
# from .functions import client_returns
# from .customer2 import client_returns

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

# ---------------------------------------------------------------------------------------------
# BRING CLIENT_RETURNS FROM CUSTOMER2.PY
# ---------------------------------------------------------------------------------------------
def serve_layout():
  df_initial = pd.DataFrame(inception_worksheet.get_all_records())
  df_initial['inception_date'] = pd.to_datetime(df_initial['inception_date'])
  df_initial['fund'] = df_initial['fund'].apply(lambda x: x.replace(' ', '_'))

  df_topup = pd.DataFrame(topup_worksheet.get_all_records())
  df_topup['top_up_date'] = pd.to_datetime(df_topup['top_up_date'])
  df_topup['fund'] = df_topup['fund'].apply(lambda x: x.replace(' ', '_'))

  df_fund = pd.DataFrame(fund_worksheet.get_all_records())
  df_fund['date'] = pd.to_datetime(df_fund['date'])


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



  # ---------------------------------------------------------------------------------------------
  # BRING CLIENT_RETURNS FROM CUSTOMER2.PY
  # ---------------------------------------------------------------------------------------------

  fund_names = ['TITANCORE FUND', 'BRIDGEVISION FUND', 'PENDULUMSTONE FUND']
  fund_names_code = ['titancore', 'bridgevision', 'pendulumstone']
  fund_dict = {i:j for i,j in zip(fund_names_code, fund_names)}

  # cardheadercolor = '#dcdbc9'
  cardheadercolor = '#dcdbe1'

  total = df_initial.merge(df_topup[['client_id', 'top_up_amount']], how='left', on='client_id').fillna(0)
  total['total_amount'] = total['inception_amount'].apply(lambda x: float(x)) + total['top_up_amount'].apply(lambda x: float(x))


  client_count = total.groupby('fund').agg({'total_amount':'sum', 'client_id':'count'}).sort_values('total_amount', ascending=False).reset_index()
  max_users = client_count['client_id'].max()
  max_count_fund = client_count[client_count['client_id'] == max_users]['fund'].tolist()[0]


  night_colors = ["#333743", "#3F4A60", "#BCBFC6"]
  # night_colors = ["#333743", "#3F4A60", "#5A6988", "#BCBFC6"]
  highest_count_fund_color = "#d6aa81"


  cnter = 0
  for i in client_count['fund']:
    if i == max_count_fund:
      client_count.loc[client_count['fund'] == i, 'color'] = highest_count_fund_color
    else:
      client_count.loc[client_count['fund'] == i, 'color'] = night_colors[cnter]
      cnter += 1


  text = client_count['total_amount'].apply(lambda x: str("{:.0}".format(x)))
  title_size = 20

  fund_pie = go.Figure(
    data=[
      go.Pie(
        labels=client_count['fund'],
        values=client_count['total_amount'],
        # text=text,
        # textinfo='label+value',
        marker_colors=client_count['color'],
        # marker_colors=night_colors,
        pull=[0.175 if fund == max_count_fund else 0 for fund in client_count['fund']],
        showlegend=False,
        direction='counterclockwise'
        # title='Investment by Fund'
      )
    ]
  )

  fund_pie.update_layout(
    title=dict(
      text='Investment by Fund',
      # x=0.5,
      # xanchor='center',
      font=dict(
        size=title_size
      )
    )
  )

  fund_pie.update_traces(
    texttemplate='%{label}<br>$ %{value:,.0f}',
    hovertemplate='%{label}:<br>$ %{value:,.0f}<br>%{percent} of total investment.<extra></extra>',
  )

  fund_pie.add_annotation(
    dict(font=dict(size=15)),
    x=1.0,
    y=-0.15,
    # xanchor='right',
    text=f'Fund <b>{max_count_fund}</b> holds the highest count of investors.',
    showarrow=False
  )

  client_investment = df_initial.merge(
      df_topup[['client_id', 'top_up_amount']], 
      how='left', 
      on='client_id'
  ).fillna(0)

  client_investment['total'] = (
      client_investment['inception_amount'].astype(float)
      + client_investment['top_up_amount'].astype(float)
  )

  # Group by client_name but only sum numeric columns
  client_investment = (
      client_investment
      .groupby('client_name', as_index=False)
      .sum(numeric_only=True)
  )

  # Keep only the columns we actually care about
  client_investment = (
      client_investment[['client_name', 'total']]
      .sort_values('total', ascending=False)
  )

  # Deduplicate by total and take the first client per total, then top 10
  client_investment = (
      client_investment
      .groupby('total', as_index=False)
      .first()
      .sort_values('total', ascending=False)
      .head(10)
  )


  # client_investment
  top_investments = go.Figure(
    go.Bar(
      x=client_investment['total'],
      y=[i+1 for i in client_investment.index.tolist()],
      orientation='h',
    )
  )

  top_investments.update_layout(
    # plot_bgcolor='#e7e9ee',
    # paper_bgcolor='#e7e9ee',
    xaxis_tickformat=',.0f',
    yaxis=dict(autorange='reversed'),
    title=dict(
      text='Top 10 Investment Amount',
      font=dict(
        size=title_size
      )
    ),
    margin=dict(
        l=50,
        r=50,
        b=50,
        pad=20
    ),
  )

  top_investments.update_yaxes(visible=False)

  top_investments.update_traces(
        marker_color='dimgray',
        hovertemplate='No. %{y}:<br>$ %{x:,.0f}<extra></extra>',
      )


  # fig.show()

  numeric_cols = total.select_dtypes(include=[np.number]).columns
  avg_grouped = total.groupby('fund')[numeric_cols].mean().reset_index()

  avg_investments = go.Figure(
    go.Bar(
      x=avg_grouped['fund'],
      y=avg_grouped['total_amount'],
      width=[0.35,]*len(avg_grouped['total_amount'])
    )
  )

  avg_investments.update_layout(
    # plot_bgcolor='#e7e9ee',
    # paper_bgcolor='#e7e9ee',
    yaxis_tickformat=',.0f',
    width=200,
    title=dict(
      text='Fund Average Client Investment',
      font=dict(
        size=title_size
      )
    ),
    margin=dict(
        l=50,
        r=50,
        b=50,
        pad=20
    ),
  )

  avg_investments.update_traces(
        marker_color='slategrey',
        hovertemplate='%{x}:<br>$ %{y:,.0f}<extra></extra>',
      )

  df_fund_copy = df_fund.copy()

  for i in df_fund_copy.set_index('date').columns:
    df_fund_copy[i+'_cum'] = ((1 + df_fund_copy[i].apply(lambda x: x/100)).cumprod() - 1)*100

  alpha_cum = round(df_fund_copy['titancore_cum'].iloc[-1],2)
  master_cum = round(df_fund_copy['bridgevision_cum'].iloc[-1],2)
  multi_cum = round(df_fund_copy['pendulumstone_cum'].iloc[-1],2)

  invest = 100

  alpha_returns = round(invest * (1 + alpha_cum/100),1)
  master_returns = round(invest * (1 + master_cum/100),1)
  multi_returns = round(invest * (1 + multi_cum/100),1)

  fig = make_subplots(
    rows=4, cols=1,
    specs=[
      [{'type':'indicator'}],[{'type':'indicator'}],[{'type':'indicator'}],[{'type':'indicator'}],
    ],
  )

  stitlefontsize = 15
  numberfontsize = 25


  fig.add_trace(
    go.Indicator(
      title={
        'text':'TITANCORE',
        'font':{
              'size':stitlefontsize
            }
      },
      value=alpha_returns,
      mode='delta',
      delta={
        'reference':invest,
        'relative':True,
        'font':{
              'size':numberfontsize
            }
      }
    ),
    row=1, col=1
  )

  fig.add_trace(
    go.Indicator(
      title={
        'text':'BRIDGEVISION',
        'font':{
              'size':stitlefontsize
            }
      },
      value=master_returns,
      mode='delta',
      delta={
        'reference':invest,
        'relative':True,
        'font':{
              'size':numberfontsize
            }
      }
    ),
    row=2, col=1
    # row=1, col=2
  )

  fig.add_trace(
    go.Indicator(
      title={
        'text':'PENDULUMSTONE',
        'font':{
              'size':stitlefontsize
            }
      },
      value=multi_returns,
      mode='delta',
      delta={
        'reference':invest,
        'relative':True,
        'font':{
              'size':numberfontsize
            } 
      }
    ),
    row=3, col=1
  )

  fig.add_trace(
    go.Indicator(
      title={
        'text':'KNIGHTMONT',
        'font':{
              'size':stitlefontsize
            }
      },
      value=multi_returns,
      mode='delta',
      delta={
        'reference':invest,
        'relative':True,
        'font':{
              'size':numberfontsize
            } 
      }
    ),
    row=4, col=1
    # row=1, col=4
  )


  fig.update_layout(
    # plot_bgcolor='#e7e9ee',
    # paper_bgcolor='#e7e9ee',
    # height=200,
    title=dict(
      text='Fund Cumulative Returns:<br>2017 - 2021',
      x=0.5,
      xanchor='center',
      font=dict(
        size=title_size
      )
    ),
  )


  df_fund_avg = df_fund.copy()
  df_fund_avg['year'] = df_fund_avg['date'].dt.year


  def cum_return_calc(y):
    cum_return = ((1+y.apply(lambda x: x/100)).cumprod() - 1)*100
    return round(cum_return.iloc[-1],2)

  avg_fund_yearly_returns = df_fund_avg.groupby('year')[['titancore', 'bridgevision', 'pendulumstone']].apply(cum_return_calc).sort_index(ascending=False).mean()


  alpha_avg = round(avg_fund_yearly_returns.loc['titancore'],1)
  master_avg = round(avg_fund_yearly_returns.loc['bridgevision'],1)
  multi_avg = round(avg_fund_yearly_returns.loc['pendulumstone'],1)


  fig_avg = make_subplots(
    rows=4, cols=1,
    specs=[
      [{'type':'indicator'}],[{'type':'indicator'}],[{'type':'indicator'}],[{'type':'indicator'}],
    ],
  )


  fig_avg.add_trace(
    go.Indicator(
      title={
        'text':'TITANCORE',
        'font':{
              'size':stitlefontsize
            }
      },
      value=alpha_avg,
      mode='number',
      number={
            'suffix':'%',
            'font':{
              'size':numberfontsize
            }
            }
    ),
    row=1, col=1
  )

  fig_avg.add_trace(
    go.Indicator(
      title={
        'text':'BRIDGEVISION',
        'font':{
              'size':stitlefontsize
            }
      },
      value=master_avg,
      mode='number',
      number={
            'suffix':'%',
            'font':{
              'size':numberfontsize
            }
            }
    ),
    row=2, col=1
    # row=1, col=2
  )

  fig_avg.add_trace(
    go.Indicator(
      title={
        'text':'PENDULUMSTONE',
        'font':{
              'size':stitlefontsize
            }
      },
      value=multi_avg,
      mode='number',
      number={
            'suffix':'%',
            'font':{
              'size':numberfontsize
            }
            }
    ),
    row=3, col=1
    # row=1, col=3
  )

  fig_avg.add_trace(
    go.Indicator(
      title={
        'text':'KNIGHTMONT',
        'font':{
              'size':stitlefontsize
            }
      },
      value=multi_avg,
      mode='number',
      number={
            'suffix':'%',
            'font':{
              'size':numberfontsize
            }
            }
    ),
    row=4, col=1
    # row=1, col=4
  )

  fig_avg.update_layout(
    # plot_bgcolor='#e7e9ee',
    # paper_bgcolor='#e7e9ee',
    # height=200,
    title=dict(
      text='Average Yearly Returns:<br>2017 - 2021',
      x=0.5,
      xanchor='center',
      font=dict(
        size=title_size
      )
    ),
  )

  total_investment = client_returns['total_invested'].sum()
  total_investment = "{:,.0f}".format(total_investment)

  total_earnings = client_returns['total_returns'].sum()
  total_earnings = "{:,.0f}".format(total_earnings)

  avg_earnings = round(client_returns['total_returns'].mean(),0)
  avg_earnings = "{:,.0f}".format(avg_earnings)

  avg_pct_returns = round(client_returns['pct_return_%'].mean(),1)
  avg_pct_returns = "{:.1f}".format(avg_pct_returns)

  df_fund_copy = df_fund.copy()
  df_fund_copy.set_index('date', inplace=True)

  for i in df_fund_copy.columns:
    df_fund_copy[i] = ((1 + df_fund_copy[i].apply(lambda x: x/100)).cumprod() - 1)*100

  df_fund_copy


  fund_combined = go.Figure(
    go.Scatter(
      x=df_fund_copy.index,
      y=df_fund_copy.iloc[:,0]/100,
      name=df_fund_copy.columns[0].replace('_', ' '),
      line_color='#151716'
    )
  )

  fund_combined.add_trace(
    go.Scatter(
      x=df_fund_copy.index,
      y=df_fund_copy.iloc[:,1]/100,
      name=df_fund_copy.columns[1].replace('_', ' '),
      line_color='#9c3933'
    )
  )

  fund_combined.add_trace(
    go.Scatter(
      x=df_fund_copy.index,
      y=df_fund_copy.iloc[:,2]/100,
      name=df_fund_copy.columns[2].replace('_', ' '),
      line_color='#e1b689'
    )
  )

  fund_combined.update_layout(
    hovermode='x unified',
    title=dict(
      text='Investment Growth (%): 2017 - 2021',
      # x=0.5,
      # xanchor='center',
      font=dict(
        size=title_size
      )
    ),
    # title="Investment Growth (%): 2017 - 2021",
    xaxis_title=None,
    yaxis_title='Cumulative Return',
    yaxis_tickformat='.1%',
    xaxis=dict(showgrid=False),
    yaxis=dict(showgrid=False),
    template=template,
    margin=dict(
      # l,r,b default margin values are 80
      l=80,
      r=150,
      b=80,
      # pad default margin value = 0. Adjusts padding between plotting area and axis lines
      pad=20
    )
  )






  ch = '#3e4659'
  cb = '#f7f2e9'
  chfontcolor = 'white'
  cbfontcolor = 'dark'

  summary_layout = html.Div([
    dcc.Store(id='current-returns'),
    navbar,
    html.Br(),
    html.Br(),
    dbc.Container([
      html.Div([
        html.A([
          html.Img(
          src='/assets/summary_portfolio_overview1.jpg',
          style={
            'width':'100%'
          }
        ),  
        ]),
      ], style={'textAlign':'center', 'box-shadow': '5px 5px 5px lightgrey'}),
      html.Br(),

      dbc.Row([
        dbc.Col([
          dbc.Card([
            dbc.CardHeader([
              html.P('Total Client Investments: ', className='card-title', style={'margin':'5px 5px 5px 5px', 'textAlign':'center', 'fontSize':18})
            ], style={'background':ch, 'color':chfontcolor,}),
            dbc.CardBody([
              html.H4(f'$ {total_investment}', style={'textAlign':'center'}),
            ], style={'background':cb, 'color':cbfontcolor})
          ], style={'border':'none', 'box-shadow': '5px 5px 5px lightgrey'})
        ]),
        dbc.Col([
          dbc.Card([
            dbc.CardHeader([
              html.P('Total Client Earnings: ', className='card-title', style={'margin':'5px 5px 5px 5px', 'textAlign':'center', 'fontSize':18})
            ], style={'background':ch, 'color':chfontcolor}),
            dbc.CardBody([
              html.H4(f'$ {total_earnings}', style={'textAlign':'center'}),
            ], style={'background':cb, 'color':cbfontcolor})
          ], style={'border':'none', 'box-shadow': '5px 5px 5px lightgrey'})
        ]),
        dbc.Col([
          dbc.Card([
            dbc.CardHeader([
              html.P('Average Portfolio Return: ', className='card-title', style={'margin':'5px 5px 5px 5px', 'textAlign':'center', 'fontSize':18})
            ], style={'background':ch, 'color':chfontcolor}),
            dbc.CardBody([
              html.H4(f'{avg_pct_returns}%', style={'textAlign':'center'}),
            ], style={'background':cb, 'color':cbfontcolor})
          ], style={'border':'none', 'box-shadow': '5px 5px 5px lightgrey'})
        ]),
      ]),


      html.Br(),


      dbc.Row(
        dcc.Graph(
            config={'displayModeBar': False},
            id='fund-overall',
            figure=fund_pie,
          )
      ),
      # html.Hr(),
      html.Br(),
      html.Br(),
  # -----------------------------------------------------------------------------------------------
  # Percentage returns in double columns
  # -----------------------------------------------------------------------------------------------
      dbc.Row([
        dbc.Col([
          dcc.Graph(
            config={'displayModeBar':False},
            id='fund_combined',
            figure=fund_combined,
          )
        ], width=6, style={'border':'none', 'box-shadow': '5px 5px 5px lightgrey'}),
        dbc.Col([
          dcc.Graph(
            config={'displayModeBar':False},
            id='fund_returns',
            figure=fig,
          )
        ], width=3, style={'border':'none', 'box-shadow': '5px 5px 5px lightgrey'}),


        dbc.Col([
          dcc.Graph(
            config={'displayModeBar':False},
            id='fund_avg',
            figure=fig_avg,
          )
        ], width=3, style={'border':'none', 'box-shadow': '5px 5px 5px lightgrey'}),        
      ]),

      html.Br(),
      html.Br(),
      html.Br(),
      html.Br(),
      
      html.Div([
        html.A([
          html.Img(
          src='/assets/summary_client.jpg',
          style={
            'width':'100%'
          }
        ),  
        ]),
      ], style={'textAlign':'center', 'box-shadow': '5px 5px 5px lightgrey'}),
      html.Br(),

      dbc.Row([
        dbc.Col([
          dcc.Graph(
            config={'displayModeBar': False},
            id='top-investments',
            figure=top_investments,
          )
        ], width=6),
        dbc.Col([
          dcc.Graph(
            config={'displayModeBar': False},
            id='avg-investments',
            figure=avg_investments,
          )
        ], width=6),
      ]),
      html.Br(),
      html.Br(),
      html.Br(),
      html.Br(),
      html.Br(),
    ])
  ])

  return summary_layout

layout = serve_layout