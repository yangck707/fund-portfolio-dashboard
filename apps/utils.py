import dash
from dash import html
import dash_bootstrap_components as dbc


navbar = html.Div([dbc.NavbarSimple([
  dbc.NavItem(dbc.NavLink('Home', href="/")),
  dbc.DropdownMenu([
    dbc.DropdownMenuItem('Titancore', href='/cpalpha'),
    dbc.DropdownMenuItem('Bridgevision', href='/cpmaster'),
    dbc.DropdownMenuItem('Pendulumstone', href='/multistrategy'),
  ],
  nav=True,
  in_navbar=True,
  label='Funds',
  ),
  dbc.NavItem(dbc.NavLink('Customer', href='/customer')),
  dbc.NavItem(dbc.NavLink('Summary', href='/summary')),
],
color='dark',
dark=True
),])