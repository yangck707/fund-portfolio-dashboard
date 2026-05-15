import dash
import dash_bootstrap_components as dbc
import os
from dotenv import load_dotenv
load_dotenv()

DATABASE_URI = os.environ.get('DATABASE_URI')

fontawesome_stylesheet = "https://use.fontawesome.com/releases/v5.8.1/css/all.css"
# meta_tags are required for the app layout to be mobile responsive
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.LUX, fontawesome_stylesheet], suppress_callback_exceptions=True,
                meta_tags=[{'name': 'viewport',
                            'content': 'width=device-width, initial-scale=1.0'}]
                )

app.config.suppress_callback_exceptions = True
server = app.server