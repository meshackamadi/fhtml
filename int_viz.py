import pandas as pd
import plotly.express as px
from fasthtml.common import fast_app, serve
from urllib.parse import parse_qs

#Imports the excel file
df = pd.read_excel("inc_exp_proj.xlsx")
df_long = df.melt(id_vars=["Category"], 
                  var_name="Week", 
                  value_name="Amount")

#Gets week numbers
df_long["Week"] = df_long["Week"].str.replace("WEEK ", "", case=False, regex=True).astype(int)

app, rt = fast_app()

def generate_dashboard(week, categories):
    """Generate visuals"""
    filtered_df = df_long[df_long["Week"] == week]

    if categories:
        filtered_df = filtered_df[filtered_df["Category"].isin(categories)]

    #categorize the data
    category_summary = filtered_df.groupby("Category")["Amount"].sum().reset_index()

    total = category_summary["Amount"].sum()
    highest = category_summary.loc[category_summary["Amount"].idxmax()] if not category_summary.empty else {"Category":"-", "Amount":0}

    pie_fig = px.pie(category_summary, names="Category", values="Amount",
                     title=f"Expenses by Category - Week {week}")
    pie_chart_html = pie_fig.to_html(full_html=False)

    #Bar Chart
    bar_fig = px.bar(category_summary, x="Category", y="Amount",
                     title=f"Expenses by Category - Week {week}",
                     text="Amount", color="Category")
    bar_chart_html = bar_fig.to_html(full_html=False)

    #Table
    table_html = category_summary.to_html(classes="table table-striped table-bordered", index=False)

    return total, highest, pie_chart_html, bar_chart_html, table_html

@rt("/")
def home(request):
    #Reads query, set week 1 as default and enable multiselection
    query = request.query_params
    week = int(query.get("week", [1])[0])  
    categories = query.get("category", [])

    #Creates a dashboard
    total, highest, pie_chart_html, bar_chart_html, table_html = generate_dashboard(week, categories)

    all_categories = df["Category"].unique()

    #Week's dropdown
    week_options = "".join(
        f'<option value="{i}" {"selected" if i==week else ""}>Week {i}</option>'
        for i in sorted(df_long["Week"].unique())
    )

    # Category multi-select
    category_options = "".join(
        f'<option value="{c}" {"selected" if c in categories else ""}>{c}</option>'
        for c in all_categories
    )

    return f"""
    <html>
    <head>
        <title>Expense & Income Dashboard</title>
        <link rel="stylesheet"
              href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css">
    </head>
    <body class="container my-4">

        <h1 class="text-center mb-4">Expense & Income Dashboard</h1>

        <!-- Filter Section -->
        <form method="get" class="row mb-4">
            <div class="col-md-4">
                <label class="form-label">Select Week</label>
                <select class="form-select" name="week" onchange="this.form.submit()">
                    {week_options}
                </select>
            </div>
            <div class="col-md-8">
                <label class="form-label">Select Categories</label>
                <select class="form-select" name="category" multiple onchange="this.form.submit()">
                    {category_options}
                </select>
                <small class="text-muted">Hold Ctrl (Windows) or Command (Mac) to select multiple</small>
            </div>
        </form>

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
                    <p class="fs-4 fw-bold">{highest['Category']} ({highest['Amount']})</p>
                </div>
            </div>
        </div>

        <!-- Charts Section -->
        <div class="row mb-4">
            <div class="col-md-6">{pie_chart_html}</div>
            <div class="col-md-6">{bar_chart_html}</div>
        </div>

        <!-- Data Table -->
        <h2 class="mt-4">Category Summary (Week {week})</h2>
        {table_html}

    </body>
    </html>
    """


if __name__ == "__main__":
    serve()
