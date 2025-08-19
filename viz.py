import pandas as pd
import plotly.express as px
from fasthtml.common import fast_app, serve

df = pd.read_excel("inc_exp_proj.xlsx")

category_summary = df.groupby("Category")["WEEK 1"].sum().reset_index()

fig = px.pie(category_summary, names="Category", values="WEEK 1", title="Expenses by Category(Pie Chart)")
chart_html = fig.to_html(full_html=False)

bar_fig = px.bar(category_summary, x="Category", y="WEEK 1",
                 title="Expenses by Category (Bar Chart)",
                 text="WEEK 1")
bar_chart_html = bar_fig.to_html(full_html=False)

# Create FastHTML app
app, rt = fast_app()

@rt("/")
def home():
    return f"""
    <html>
    <head>
        <link rel="stylesheet"
              href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css">
    </head>
    <body class="container">
        <h1 class="text-center my-4">Expense & Income Dashboard</h1>

        <div class="row">
            <div class="col-md-6">{chart_html}</div>
            <div class="col-md-6">{bar_chart_html}</div>
        </div>
    </body>
    </html>
"""

if __name__ == "__main__":
    serve()