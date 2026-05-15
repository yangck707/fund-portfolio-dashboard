import dash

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
from .database import df_fund, df_initial, df_topup
from .utils import navbar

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

fund_names = ['TITANCORE FUND', 'BRIDGEVISION FUND', 'PENDULUMSTONE FUND']
fund_dict = {i:j for i,j in zip(df_fund.columns[1:], fund_names)}

current_fund = 'pendulumstone'

initial_amounts = df_initial[df_initial['fund'] == 'pendulumstone']['inception_amount'].apply(lambda x: float(x)).sum()
topup_amounts = df_topup[df_topup['fund'] == 'pendulumstone']['top_up_amount'].apply(lambda x: float(x)).sum()

total_invested = initial_amounts + topup_amounts

df = df_fund[['date', current_fund]]
df['cumulative'] = ((1 + df[current_fund].apply(lambda x: x/100)).cumprod() - 1)*100
df['title date'] = df['date'].apply(lambda x: x.strftime('%b %Y'))

df['color'] = np.where(df[current_fund]<0, 'lightslategray', 'lightsteelblue')

fund_performance = df['cumulative'].values.tolist()[-1]
fund_average = df[current_fund].mean()

barname = 'monthly net return (%)'

single_bar = go.Figure(
  go.Bar(
    x=df.date,
    y=df[current_fund]/100,
    marker_color=df['color'],
    name=barname,
    customdata=df['title date']
  )
)
single_bar.update_layout(
    yaxis=dict(showgrid=False),
    hovermode='x unified',
    yaxis_tickformat = '.1%',
    # title='CONDITION 1 - Only final year 2022 selected',
    title=f'{fund_dict[current_fund]}: Monthly Net Return (%)',
    yaxis_title='Returns',
    template=template,
    margin=dict(
      l=50,
      r=50,
      b=50,
      pad=20
    )
  )

cumulative_returns = go.Figure(
  go.Scatter(
    x=df.date,
    y=df['cumulative']/100,
    mode='lines',
    name='Cumulative Returns',
    customdata=df['title date'],
    marker_color='dimgray'
  )
)

cumulative_returns.update_layout(
  hovermode='x unified',
  title="Investment Growth (%): 2017 - 2021",
  xaxis_title=None,
  yaxis_title='Cumulative Return',
  yaxis_tickformat='.1%',
  xaxis=dict(showgrid=False),
  yaxis=dict(showgrid=False),
  template=template,
  margin=dict(
    l=50,
    r=50,
    b=50,
    pad=20
  )
)

df_table = df_fund[['date', current_fund]]
df_table = df_table.rename(columns={current_fund:'returns'})
df_table['returns'] = df_table['returns'].apply(lambda x: float(x))
df_table['month'] = df_table['date'].apply(lambda x: x.strftime('%b'))
df_table['year'] = df_table['date'].apply(lambda x: x.strftime('%Y'))
years = sorted(list(df_table['year'].unique()), reverse=True)

df_table_list = [df_table[df_table['year'] == year] for year in years]

datatable = pd.DataFrame()

for i in df_table_list:
  df_ = i.T
  df_.columns = df_.loc['month'].values.flatten().tolist()
  year = df_.loc['year'].iloc[0]
  year
  df_ = df_.loc[['returns']]
  df_.index = [year]
  datatable = pd.concat([datatable, df_])

for i in datatable.columns:
  datatable[i] = datatable[i].apply(lambda x: float(x))

datatable.index.name = 'year'

cumdf = pd.DataFrame(columns=['year', 'yearly returns'])
# cumlist = []
for i in df_table.year.unique():
  df = df_table[df_table.date.dt.year == int(i)]
  cumvalue = (((1 + df['returns'].apply(lambda x: x/100)).cumprod() - 1)*100).values.tolist()[-1]
  cumdf.loc[len(cumdf)] = [i,cumvalue]

# (((1 + cpalpha17['cp_alpha'].apply(lambda x: x/100)).cumprod() - 1)*100).values.tolist()[-1]
cumdf = cumdf.sort_values('year', ascending=False)
# cumdf.year = cumdf.year.apply(lambda x: int(x))
cumdf['yearly returns'] = round(cumdf['yearly returns'], 2)
cumdf.set_index('year', inplace=True)

datatable = pd.concat([datatable, cumdf['yearly returns']], axis=1)

datatable = datatable.reset_index()

layout = html.Div([
  navbar,  

  dbc.Container([
    # html.Img(src='/assets/picture1.jpg'),
    html.Br(),
    html.Br(),
    html.Div([
      html.A([
        html.Img(
        # src='/assets/multi.jpg',
        src='/assets/pendulumstone.png',
        style={
          'width':'100%'
        }
      ),  
      ]),
    ], style={'textAlign':'center'}),

    html.Br(),
    html.Br(),

    dbc.Row([
      dbc.Col([
        dbc.Card([
          dbc.CardHeader(['Total client investments :'], style={'fontSize':18, 'textAlign':'center'}),
          dbc.CardBody([
            html.H3(f'{"$ {:,.0f}".format(total_invested)}', style={'textAlign':'center'}),
          ])
        ])
      ]),
      dbc.Col([
        dbc.Card([
          dbc.CardHeader(['Fund investment growth :'], style={'fontSize':18, 'textAlign':'center'}),
          dbc.CardBody([
            html.H3(f'{"{:.2%}".format(fund_performance/100)}', style={'textAlign':'center'}),
          ])
        ])
      ]),
      dbc.Col([
        dbc.Card([
          dbc.CardHeader(['Average monthly returns :'], style={'fontSize':18, 'textAlign':'center'}),
          dbc.CardBody([
            html.H3(f'{"{:.2%}".format(fund_average/100)}', style={'textAlign':'center'}),
          ])
        ])
      ]),
    ]),

    dbc.Row([
      dbc.Col([
        dcc.Graph(
          # id='individual-funds-graph',
          figure=single_bar,
          config={'displayModeBar': False},
          # config={'scrollZoom': True}
        )
      ], width = 7),
      dbc.Col([
        dcc.Graph(
          # id='individual-funds-graph',
          figure=cumulative_returns,
          config={'displayModeBar': False},
          # config={'scrollZoom': True}
        )
      ], width = 5),
    ]),

    html.Br(),
    html.Br(),

    html.H3('Monthly Net Returns Table (%)'),
    html.Br(),
    dbc.Row([
      html.Div([
        dash_table.DataTable(
          data=datatable.to_dict('records'),
          columns=[{'name':i, 'id':i} if i=='year' else {'name':i, 'id':i, 'type':'numeric', 'format':Format(precision=2, scheme=Scheme.fixed)} for i in datatable.columns],
          style_as_list_view=True,
          style_cell={
            # 'font-family':'sans-serif',
            'padding':'5px',
            'minWidth':'30px',
            'width':'30px',
            'maxWidth':'30px',
          },
          style_cell_conditional=[
            {'if':{'column_id':'year'},
            'minWidth':'40px',
            'width':'40px',
            'maxWidth':'40px',
            'textAlign':'left',
            'fontWeight':'bold',
            },
            {'if':{'column_id':'yearly returns'},
            'minWidth':'60px',
            'width':'60px',
            'maxWidth':'60px',
            'textAlign':'center',
            'fontWeight':'bold',
            }
          ],
          style_data_conditional=[
            {
              'if':{'row_index':'odd'},
              'backgroundColor':'#f1f2f2',
            }
          ],
          style_header={
            'backgroundColor':'#dcdbe1',
            'fontWeight':'bold',
          },
        )
      ]),
    ]),
    html.Br(),
    html.P("Return Calculation: Monthly return is calculated by taking the change in the Fund's NAV during the period, and dividing by the initial NAV. Yearly return is calculated by taking the change in the Fund's NAV during the period, and dividing by the initial NAV. Net return after all costs, management fees and performance fees.", style={'fontSize':10}),
    html.Hr(),
    html.Br(),
    html.H3('Why choose this fund?'),
    html.Br(),

    dbc.Row([
      dbc.Col([
        dbc.Card([
          
          dbc.CardHeader([
            html.H4("Access to Alternative Investment Strategies", className='card-title', style={'margin':'5px 5px 5px 5px'}),
          ], style={'height':'130px'}),
          dbc.CardImg(src='/assets/firstcard.png', top=True),
          dbc.CardBody([
            # html.H4("Access to Alternative Investment Strategies", className='card-title'),
            html.P("The Fund follows a top-down global macro investment strategy, aiming to systematically identify market inefficiencies and capitalize on mispricing opportunities by employing both long and short positions across a diverse selection of highly liquid asset classes", className='card-text')
          ], style={'height':'350px'}),
        ], style={'border':'none', 'box-shadow': '5px 5px 5px lightgrey'}),
      ]),
      dbc.Col([
        dbc.Card([
          
          dbc.CardHeader([
            html.H4(["Effective Portfolio Diversification", html.Br(), " "], className='card-title', style={'margin':'5px 5px 5px 5px'}),
          ], style={'height':'130px'}),
          dbc.CardImg(src='/assets/secondcard.png', top=True),
          dbc.CardBody([
            # html.H4(["Effective Portfolio Diversification", html.Br(), " "], className='card-title'),
            html.P("Incorporating our Fund into investment portfolios can provide investors with enhanced diversification, as the Fund aims to generate positive absolute returns over the medium to long term, irrespective of the performance of traditional asset classes", className='card-text')
          ], style={'height':'350px'}),
        ], style={'border':'none', 'box-shadow': '5px 5px 5px lightgrey'}),
      ]),
      dbc.Col([
        dbc.Card([
          
          dbc.CardHeader([
            html.H4("Driven by Research and Technology Innovation", className='card-title', style={'margin':'5px 5px 5px 5px'}),
          ], style={'height':'130px'}),
          dbc.CardImg(src='/assets/thirdcard.png', top=True),
          dbc.CardBody([
            # html.H4("Driven by Research and Technology Innovation", className='card-title'),
            html.P("Our primary goal is to create a meaningful impact for our clients by integrating comprehensive academic research with advanced algorithms, big data, artificial intelligence, and machine learning techniques. This fusion of expertise allows us to effectively navigate the global investment landscape", className='card-text')
          ], style={'height':'350px'}),
        ], style={'border':'none', 'box-shadow': '5px 5px 5px lightgrey'}),
      ]),
      dbc.Col([
        dbc.Card([
          
          dbc.CardHeader([
            html.H4("World-Class Experienced Investment Team", className='card-title', style={'margin':'5px 5px 5px 5px'}),
          ], style={'height':'130px'}),
          dbc.CardImg(src='/assets/fourthcard.png', top=True),
          dbc.CardBody([
            # html.H4("World-Class Experienced Investment Team", className='card-title'),
            html.P("The fund manager's disciplined approach to diversifying client portfolios and implementing forward-looking strategies has led to a track record of impressive absolute return performance over the years. This success can be attributed to the expertise of a highly skilled team comprising world-class economists, data scientists, quantitative analysts, and technology engineers.")
          ], style={'height':'350px'}),
        ], style={'border':'none', 'box-shadow': '5px 5px 5px lightgrey'}),
      ]),
    ]),


    html.Br(),
    html.Br(),

    html.Div([
      html.Img(
        src='/assets/fund_philosophy.png',
        style={
          'width':'100%'
        }
      ),  
    ], style={'textAlign':'center'}),

    html.Br(),
    html.Br(),


      
  ])
  

  
])


'''
-----------------------------------------------------------------------------------------
CALLBACK 1 : BAR CHART OF SELECTED MUTUAL FUND PERFORMANCE & CUMULATIVE RETURNS SCATTER PLOT
-----------------------------------------------------------------------------------------
'''
