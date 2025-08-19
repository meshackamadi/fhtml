import pandas as pd
import plotly.express as px
from fasthtml.common import fast_app, serve
from urllib.parse import parse_qs

df = pd.read_excel("inc_exp_proj.xlsx")

# disolve data to long format
week_cols = [c for c in df.columns if c.startswith("WEEK")]
df_long = df.melt(id_vars=["Category"], value_vars=week_cols,
                  var_name="Week", value_name="Amount")

category_summary = df.groupby("Category")["WEEK 1"].sum().reset_index()
total = df["WEEK 1"].sum()
highest = category_summary.loc[category_summary["WEEK 1"].idxmax()]

total = df["WEEK 1"].sum()
highest = category_summary.loc[category_summary["WEEK 1"].idxmax()]

# Pie Chart
pie_fig = px.pie(category_summary, names="Category", values="WEEK 1",
                 title="Expenses by Category (Pie Chart)")
pie_chart_html = pie_fig.to_html(full_html=False)

# Bar chart
bar_fig = px.bar(category_summary, x="Category", y="WEEK 1",
                 title="Expenses by Category (Bar Chart)",
                 text="WEEK 1", color="Category")
bar_chart_html = bar_fig.to_html(full_html=False)

# Trend across 25 weeks
line_fig = px.line(df_long, x="Week", y="Amount", color="Category",
                   title="Expense Trends Across Weeks")
line_chart_html = line_fig.to_html(full_html=False)

# Table
table_html = category_summary.to_html(classes="table table-striped table-bordered", index=False)

# ---- FastHTML App ----
app, rt = fast_app()

@rt("/")
def home():
    return f"""
    <html>
    <head>
        <title>Expense & Income Dashboard</title>
        <!-- Bootstrap CSS -->
        <link rel="stylesheet"
              href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css">
    </head>
    <body class="container my-4">

        <h1 class="text-center mb-4">Expense & Income Dashboard</h1>

        <!-- KPI Section -->
        <div class="row text-center mb-4">
            <div class="col-md-6">
                <div class="card shadow-sm p-3">
                    <h4>Total Expenses</h4>
                    <p class="fs-4 fw-bold">{total}</p>
                </div>
            </div>
            <div class="col-md-6">
                <div class="card shadow-sm p-3">
                    <h4>Top Category</h4>
                    <p class="fs-4 fw-bold">{highest['Category']} ({highest['WEEK 1']})</p>
                </div>
            </div>
        </div>

        <!-- Charts Section -->
        <div class="row mb-4">
            <div class="col-md-6">{pie_chart_html}</div>
            <div class="col-md-6">{bar_chart_html}</div>
        </div>

        <div class="row mb-4">
            <div class="col-md-12">{line_chart_html}</div>
        </div>

        <!-- Data Table -->
        <h2 class="mt-4">Category Summary (Week 1)</h2>
        {table_html}

    </body>
    </html>
    """

if __name__ == "__main__":
    serve()