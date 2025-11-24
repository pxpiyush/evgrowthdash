import dash
from dash import dcc, html, Input, Output, State
import dash_bootstrap_components as dbc
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from data_loader import generate_global_forecast_data, generate_adoption_map_data, generate_policy_impact_data

# Load Data
df_forecast = generate_global_forecast_data()
df_adoption = generate_adoption_map_data()
df_policy = generate_policy_impact_data()

# Initialize App
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.SLATE])
server = app.server

# --- Layout Components ---

def create_header():
    return dbc.Row([
        dbc.Col(html.H1("EV Market Forecast Dashboard (2024-2030)", className="text-center my-4"), width=12)
    ])

def create_kpi_cards():
    # Calculate KPIs based on Base scenario globally for 2030
    base_2030 = df_forecast[(df_forecast['Year'] == 2030) & (df_forecast['Region'] == 'Global') & (df_forecast['Scenario'] == 'Base')]['Sales (Millions)'].values[0]
    base_2024 = df_forecast[(df_forecast['Year'] == 2024) & (df_forecast['Region'] == 'Global') & (df_forecast['Scenario'] == 'Base')]['Sales (Millions)'].values[0]
    growth_rate = ((base_2030 - base_2024) / base_2024) * 100
    
    # Top region in 2030
    df_2030_regions = df_forecast[(df_forecast['Year'] == 2030) & (df_forecast['Region'] != 'Global') & (df_forecast['Scenario'] == 'Base')]
    top_region = df_2030_regions.loc[df_2030_regions['Sales (Millions)'].idxmax()]['Region']

    return dbc.Row([
        dbc.Col(dbc.Card([
            dbc.CardBody([
                html.H4("Total Sales 2030", className="kpi-label"),
                html.H2(f"{base_2030}M", className="kpi-value")
            ])
        ], className="mb-4"), width=4),
        dbc.Col(dbc.Card([
            dbc.CardBody([
                html.H4("Growth (2024-2030)", className="kpi-label"),
                html.H2(f"+{growth_rate:.1f}%", className="kpi-value", style={"color": "#4ade80"})
            ])
        ], className="mb-4"), width=4),
        dbc.Col(dbc.Card([
            dbc.CardBody([
                html.H4("Top Market 2030", className="kpi-label"),
                html.H2(top_region, className="kpi-value", style={"color": "#f472b6"})
            ])
        ], className="mb-4"), width=4),
    ])

def create_control_panel():
    return dbc.Card([
        dbc.CardBody([
            html.H5("Forecast Controls", className="card-title mb-3"),
            html.Label("Select Region:"),
            dcc.Dropdown(
                id='region-dropdown',
                options=[{'label': r, 'value': r} for r in df_forecast['Region'].unique()],
                value='Global',
                clearable=False,
                className="mb-3 text-dark" 
            ),
            html.Label("Select Scenario:"),
            dcc.RadioItems(
                id='scenario-radio',
                options=[
                    {'label': ' Conservative', 'value': 'Conservative'},
                    {'label': ' Base', 'value': 'Base'},
                    {'label': ' Aggressive', 'value': 'Aggressive'},
                ],
                value='Base',
                labelStyle={'display': 'block', 'marginBottom': '5px'},
                inputStyle={"marginRight": "5px"}
            )
        ])
    ], className="control-panel")

# --- App Layout ---
app.layout = dbc.Container([
    create_header(),
    create_kpi_cards(),
    dbc.Row([
        dbc.Col(create_control_panel(), width=3),
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("Market Growth Forecast"),
                dbc.CardBody(dcc.Graph(id='forecast-chart'))
            ], className="mb-4")
        ], width=9)
    ]),
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("Global Adoption Rates (2024)"),
                dbc.CardBody(dcc.Graph(id='adoption-map'))
            ])
        ], width=8),
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("Policy Impact Analysis"),
                dbc.CardBody(dcc.Graph(id='policy-chart'))
            ])
        ], width=4)
    ], className="mb-5")
], fluid=True)

# --- Callbacks ---

@app.callback(
    Output('forecast-chart', 'figure'),
    [Input('region-dropdown', 'value'),
     Input('scenario-radio', 'value')]
)
def update_forecast_chart(region, scenario):
    filtered_df = df_forecast[(df_forecast['Region'] == region)]
    
    # If Global, show all scenarios for comparison? Or just the selected one?
    # Let's show the selected scenario for the selected region, 
    # BUT if specific scenario selected, maybe show comparison?
    # Simpler: Show the selected region's data for ALL scenarios if "Global" scenario selected?
    # Actually, let's just show the selected scenario trend line, 
    # and maybe faint lines for others if useful.
    # For now, simple: Filter by region and scenario.
    
    # Better UX: Show all scenarios for the selected region to allow comparison
    filtered_df_all_scenarios = df_forecast[df_forecast['Region'] == region]
    
    fig = px.line(filtered_df_all_scenarios, x='Year', y='Sales (Millions)', color='Scenario',
                  markers=True, title=f"EV Sales Forecast: {region}")
    
    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font_color='#e2e8f0',
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=True, gridcolor='#334155')
    )
    return fig

@app.callback(
    Output('adoption-map', 'figure'),
    [Input('region-dropdown', 'value')] # Dummy input to trigger on load
)
def update_map(_):
    fig = px.choropleth(df_adoption, locations="Code",
                        color="Adoption Rate",
                        hover_name="Country",
                        color_continuous_scale=px.colors.sequential.Plasma,
                        title="EV Market Share by Country (2024)")
    
    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font_color='#e2e8f0',
        geo=dict(
            bgcolor='rgba(0,0,0,0)',
            showlakes=False,
            showframe=False,
            coastlinecolor="#334155"
        )
    )
    return fig

@app.callback(
    Output('policy-chart', 'figure'),
    [Input('region-dropdown', 'value')]
)
def update_policy_chart(region):
    # Map region to policy data region (Global, Europe, China, North America)
    # If specific country selected (not in list), default to Global or nearest region?
    # Our dropdown is regions from forecast data: Global, China, Europe, NA, ROW.
    
    target_region = region if region in df_policy['Region'].unique() else 'Global'
    
    filtered_df = df_policy[df_policy['Region'] == target_region]
    
    fig = px.bar(filtered_df, x='Factor', y='Impact Score', color='Impact Score',
                 color_continuous_scale='Viridis', title=f"Policy Drivers: {target_region}")
    
    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font_color='#e2e8f0',
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=True, gridcolor='#334155')
    )
    return fig

if __name__ == '__main__':
    app.run(debug=True)
