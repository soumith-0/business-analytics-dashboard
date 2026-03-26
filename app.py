import dash
from dash import dcc, html, dash_table
from dash.dependencies import Input, Output
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

# Import our custom data processing module
import data_processing as dp

# Initialize the data
try:
    df = dp.load_data()
except FileNotFoundError:
    print("Warning: sales_data.csv not found. Please run data_generator.py first.")
    df = pd.DataFrame(columns=['Date', 'Region', 'Category', 'Sub-Category', 'Revenue', 'Profit', 'Year', 'Month', 'Month_Name'])

# Initialize the Dash app
app = dash.Dash(__name__, external_stylesheets=['assets/style.css'])
app.title = "Business Analytics Dashboard"

# Ensure assets folder exists for CSS (Dash uses this automatically if it exists)
app.index_string = '''
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
        <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>
'''


# Define the layout
app.layout = html.Div(className='dashboard-container', children=[
    html.Div(className='sidebar', children=[
        html.H2('Data Analytics', className='logo-text'),
        html.P('Interactive Sales Dashboard', className='sub-logo-text'),
        html.Hr(),
        
        html.Div(className='filter-section', children=[
            html.H4('Filters'),
            html.Label('Select Region:'),
            dcc.Dropdown(
                id='region-filter',
                options=[{'label': i, 'value': i} for i in sorted(df['Region'].unique())] if not df.empty else [],
                value=None,
                multi=True,
                placeholder="All Regions",
                className='dropdown'
            ),
            
            html.Br(),
            html.Label('Select Category:'),
            dcc.Dropdown(
                id='category-filter',
                options=[{'label': i, 'value': i} for i in sorted(df['Category'].unique())] if not df.empty else [],
                value=None,
                multi=True,
                placeholder="All Categories",
                className='dropdown'
            ),
            
            html.Br(),
            html.Label('Date Range:'),
            dcc.DatePickerRange(
                id='date-filter',
                min_date_allowed=df['Date'].min() if not df.empty else None,
                max_date_allowed=df['Date'].max() if not df.empty else None,
                start_date=df['Date'].min() if not df.empty else None,
                end_date=df['Date'].max() if not df.empty else None,
                className='date-picker'
            )
        ])
    ]),
    
    html.Div(className='main-content', children=[
        html.Div(className='header', children=[
            html.H1('Executive Summary')
        ]),
        
        # KPI Cards Row
        html.Div(className='kpi-container', children=[
            html.Div(className='card kpi-card', children=[
                html.H4('Total Revenue'),
                html.H2(id='kpi-revenue', className='kpi-value')
            ]),
            html.Div(className='card kpi-card', children=[
                html.H4('Total Profit'),
                html.H2(id='kpi-profit', className='kpi-value')
            ]),
            html.Div(className='card kpi-card', children=[
                html.H4('Total Orders'),
                html.H2(id='kpi-orders', className='kpi-value')
            ]),
            html.Div(className='card kpi-card', children=[
                html.H4('Profit Margin'),
                html.H2(id='kpi-margin', className='kpi-value')
            ])
        ]),
        
        # Charts Row 1
        html.Div(className='charts-row', children=[
            html.Div(className='card chart-container', children=[
                dcc.Graph(id='trend-chart')
            ], style={'flex': '2'}),
            html.Div(className='card chart-container', children=[
                dcc.Graph(id='category-chart')
            ], style={'flex': '1'})
        ]),
        
        # Charts Row 2
        html.Div(className='charts-row', children=[
            html.Div(className='card chart-container', children=[
                dcc.Graph(id='region-chart')
            ], style={'flex': '1'}),
            html.Div(className='card chart-container data-table-container', children=[
                html.H3("Recent Transactions", style={'margin-bottom':'10px', 'color':'#333'}),
                dash_table.DataTable(
                    id='data-table',
                    page_size=10,
                    style_table={'overflowX': 'auto'},
                    style_cell={
                        'fontFamily': 'Inter, sans-serif',
                        'textAlign': 'left',
                        'padding': '10px'
                    },
                    style_header={
                        'backgroundColor': '#f8f9fa',
                        'fontWeight': 'bold',
                        'borderBottom': '1px solid #dee2e6'
                    },
                    style_data={
                        'borderBottom': '1px solid #f1f3f5'
                    }
                )
            ], style={'flex': '1'})
        ])
    ])
])

# Callbacks for interactivity
@app.callback(
    [Output('kpi-revenue', 'children'),
     Output('kpi-profit', 'children'),
     Output('kpi-orders', 'children'),
     Output('kpi-margin', 'children'),
     Output('trend-chart', 'figure'),
     Output('category-chart', 'figure'),
     Output('region-chart', 'figure'),
     Output('data-table', 'data'),
     Output('data-table', 'columns')],
    [Input('region-filter', 'value'),
     Input('category-filter', 'value'),
     Input('date-filter', 'start_date'),
     Input('date-filter', 'end_date')]
)
def update_dashboard(selected_regions, selected_categories, start_date, end_date):
    filtered_df = df.copy()
    
    # Apply Filters
    if selected_regions:
        filtered_df = filtered_df[filtered_df['Region'].isin(selected_regions)]
    if selected_categories:
        filtered_df = filtered_df[filtered_df['Category'].isin(selected_categories)]
    if start_date and end_date:
        filtered_df = filtered_df[(filtered_df['Date'] >= start_date) & (filtered_df['Date'] <= end_date)]
        
    # Calculate KPIs
    rev, prof, ords, mar = dp.get_kpis(filtered_df)
    
    # Format KPIs
    rev_str = f"${rev:,.0f}"
    prof_str = f"${prof:,.0f}"
    ords_str = f"{ords:,}"
    mar_str = f"{mar:.1f}%"
    
    # 1. Trend Chart (Revenue by Month)
    monthly_sales = dp.get_revenue_by_month(filtered_df)
    trend_fig = px.line(
        monthly_sales, 
        x='Month_Name', 
        y='Revenue',
        title='Monthly Revenue Trend',
        markers=True,
        template='plotly_white',
        color_discrete_sequence=['#4361ee']
    )
    trend_fig.update_layout(
        margin=dict(l=20, r=20, t=40, b=20),
        xaxis_title=None,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
    )
    
    # 2. Category Donut Chart
    cat_sales = dp.get_sales_by_category(filtered_df)
    cat_fig = px.pie(
        cat_sales, 
        values='Revenue', 
        names='Category',
        hole=0.6,
        title='Revenue by Category',
        color_discrete_sequence=px.colors.qualitative.Pastel
    )
    cat_fig.update_layout(margin=dict(l=20, r=20, t=40, b=20), paper_bgcolor='rgba(0,0,0,0)')
    
    # 3. Region Bar Chart
    region_sales = dp.get_sales_by_region(filtered_df)
    region_fig = px.bar(
        region_sales.sort_values('Revenue', ascending=True),
        x='Revenue',
        y='Region',
        orientation='h',
        title='Revenue by Region',
        color='Revenue',
        color_continuous_scale='Blues'
    )
    region_fig.update_layout(
        margin=dict(l=20, r=20, t=40, b=20),
        xaxis_title=None,
        yaxis_title=None,
        showlegend=False,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
    )
    
    # 4. Data Table
    table_df = filtered_df[['Date', 'Region', 'Category', 'Revenue', 'Profit']].sort_values('Date', ascending=False).head(50)
    table_df['Date'] = table_df['Date'].dt.strftime('%Y-%m-%d')
    table_df['Revenue'] = table_df['Revenue'].apply(lambda x: f"${x:,.2f}")
    table_df['Profit'] = table_df['Profit'].apply(lambda x: f"${x:,.2f}")
    
    columns = [{'name': col, 'id': col} for col in table_df.columns]
    data = table_df.to_dict('records')
    
    return rev_str, prof_str, ords_str, mar_str, trend_fig, cat_fig, region_fig, data, columns

if __name__ == '__main__':
    app.run(debug=True, port=8050)
