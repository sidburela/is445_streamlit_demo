import streamlit as st
import pandas as pd
import altair as alt

st.set_page_config(
    page_title="The Other Side of the Golden State: 35 Years of Unemployment",
    layout="wide"
)

alt.data_transformers.disable_max_rows()

url = "https://publish.data.ca.gov/dataset/74b655ae-6158-41ab-81ef-a02984a17cc1/resource/0d49b0b6-a012-4041-82cb-acebd0d3e8b4/download/laborforceandunemployment_annual_202668.csv"

df = pd.read_csv(url)

california = df[df["Area Type"] == "State"].copy()
counties = df[df["Area Type"] == "County"].copy()

california = california.sort_values("Year")
counties = counties.sort_values("Year")

st.title("The Other Side of the Golden State: 35 Years of Unemployment")

st.caption("By Sid Burela")



st.markdown("""
California's job market has experienced significant changes over the past
35 years. From the Great Recession to the COVID-19 pandemic, periods of
economic uncertainty have affected the ability of Californians to find
and maintain employment. However, these changes have not affected every
part of the state equally. Looking at unemployment rates over time and
across different counties can help us understand how California's economy
has changed and how these changes have affected its residents.
""")

st.header("How Has Unemployment Changed Over Time?")

st.markdown("""
Click and drag across the line chart to select a range of years.
The bar chart below will update to show the 10 counties with the
highest average unemployment rates during that period.
Double-click the line chart to reset your selection.
""")

brush = alt.selection_interval(encodings=["x"])

driver = alt.Chart(california).mark_line(
    point=True,
    color="steelblue"
).encode(
    x=alt.X(
        "Year:Q",
        title="Year",
        axis=alt.Axis(format="d"),
        scale=alt.Scale(domain=[1990, 2025])
    ),
    y=alt.Y(
        "Unemployment Rate:Q",
        title="Unemployment Rate (%)"
    ),
    tooltip=[
        alt.Tooltip("Year:Q", format="d"),
        alt.Tooltip("Unemployment Rate:Q", format=".1f")
    ]
).add_params(
    brush
).properties(
    height=350,
    title="California's Annual Unemployment Rate"
)

county_chart = alt.Chart(counties).transform_filter(
    brush
).transform_aggregate(
    Average_Rate="mean(Unemployment Rate)",
    groupby=["Area Name"]
).transform_window(
    rank="row_number()",
    sort=[alt.SortField("Average_Rate", order="descending")]
).transform_filter(
    alt.datum.rank <= 10
).mark_bar(
    color="steelblue"
).encode(
    x=alt.X(
        "Average_Rate:Q",
        title="Average Unemployment Rate (%)"
    ),
    y=alt.Y(
        "Area Name:N",
        sort="-x",
        title="County"
    ),
    tooltip=[
        alt.Tooltip("Area Name:N", title="County"),
        alt.Tooltip(
            "Average_Rate:Q",
            title="Average Unemployment Rate (%)",
            format=".2f"
        )
    ]
).properties(
    height=350,
    title="10 Counties with the Highest Unemployment Rates"
)

dashboard = alt.vconcat(
    driver,
    county_chart
).configure_axis(
    labelFontSize=13,
    titleFontSize=15
).configure_title(
    fontSize=18
)

st.markdown("""
Two of the most significant increases in California's unemployment
rate occurred around the Great Recession and the COVID-19 pandemic.
California's unemployment rate reached approximately 12.3% in 2010
and 10.1% in 2020. However, California was not the only state affected
by these events. Comparing California's unemployment rate with the
national rate helps put these increases into perspective and shows
how the state's job market performed relative to the rest of the
country.
""")

st.header("Was California Alone?")

us_url = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=UNRATENSA"

us = pd.read_csv(us_url)

us["Year"] = pd.to_datetime(us.iloc[:, 0]).dt.year
us["UNRATENSA"] = pd.to_numeric(us["UNRATENSA"], errors="coerce")

us = us.groupby("Year")["UNRATENSA"].mean().reset_index()

us = us[us["Year"].between(1990, 2025)]

us = us.rename(columns={"UNRATENSA": "Unemployment Rate"})
us["Region"] = "United States"

ca = california[["Year", "Unemployment Rate"]].copy()
ca["Region"] = "California"

comparison = pd.concat([ca, us], ignore_index=True)

national_chart = alt.Chart(comparison).mark_line(
    point=True
).encode(
    x=alt.X(
        "Year:Q",
        title="Year",
        axis=alt.Axis(format="d"),
        scale=alt.Scale(domain=[1990, 2025])
    ),
    y=alt.Y(
        "Unemployment Rate:Q",
        title="Unemployment Rate (%)"
    ),
    color=alt.Color(
        "Region:N",
        title="Region",
        scale=alt.Scale(
            domain=["California", "United States"],
            range=["steelblue", "darkorange"]
        )
    ),
    tooltip=[
        alt.Tooltip("Region:N"),
        alt.Tooltip("Year:Q", format="d"),
        alt.Tooltip("Unemployment Rate:Q", format=".2f")
    ]
).properties(
    height=400,
    title="California vs. United States Unemployment Rates"
).configure_axis(
    labelFontSize=13,
    titleFontSize=15
).configure_title(
    fontSize=18
).configure_legend(
    labelFontSize=13,
    titleFontSize=15
)

st.altair_chart(national_chart, use_container_width=True)

st.caption(
    "Visualization created by Sidhant Burela. "
    "Sources: California Employment Development Department "
    "and U.S. Bureau of Labor Statistics via FRED."
)

st.markdown(
    "[National Unemployment Dataset]"
    "(https://fred.stlouisfed.org/series/UNRATENSA)"
)

st.caption(
    "National rates are calculated by averaging available monthly "
    "unemployment rates for each year. October 2025 data is missing "
    "due to the federal government shutdown."
)

st.altair_chart(dashboard, use_container_width=True)

st.markdown("""
Although comparing California to the rest of the country helps explain
larger economic trends, statewide unemployment rates do not tell the
whole story. Different parts of California have different industries
and employment opportunities, meaning that an economic downturn may
affect one county more severely than another. Comparing unemployment
rates in 2010 and 2020 gives us a better understanding of how different
communities experienced these two periods of economic uncertainty.
""")

st.header("How Did Different Counties Experience Economic Downturns?")

selected_counties = [
    "Imperial",
    "Los Angeles",
    "Alameda",
    "San Diego",
    "Santa Clara"
]

county_comparison = counties.copy()

county_comparison["County"] = county_comparison["Area Name"].str.replace(
    " County", "", regex=False
)

county_comparison = county_comparison[
    (county_comparison["County"].isin(selected_counties)) &
    (county_comparison["Year"].isin([2010, 2020]))
]

recession_chart = alt.Chart(county_comparison).mark_bar().encode(
    x=alt.X(
        "Unemployment Rate:Q",
        title="Unemployment Rate (%)",
        stack=None
    ),
    y=alt.Y(
        "County:N",
        title="County",
        sort=selected_counties
    ),
    yOffset=alt.YOffset("Year:O"),
    color=alt.Color(
        "Year:O",
        title="Year",
        scale=alt.Scale(
            domain=[2010, 2020],
            range=["steelblue", "darkorange"]
        )
    ),
    tooltip=[
        alt.Tooltip("County:N"),
        alt.Tooltip("Year:O"),
        alt.Tooltip("Unemployment Rate:Q", format=".1f")
    ]
).properties(
    height=350,
    title="County Unemployment Rates in 2010 and 2020"
).configure_axis(
    labelFontSize=13,
    titleFontSize=15
).configure_title(
    fontSize=18
).configure_legend(
    labelFontSize=13,
    titleFontSize=15
)

st.altair_chart(recession_chart, use_container_width=True)

st.caption(
    "Visualization created by Sidhant Burela. "
    "Source: California Employment Development Department."

)
    
st.markdown("""
One of the most noticeable differences in the county comparison is
how much higher unemployment was in Imperial County compared to
the other four counties. In 2010, Imperial County had an unemployment
rate of approximately 29%, while Santa Clara County had a rate of
around 10.5%. Even though both counties experienced the same national
economic downturn, their unemployment rates were considerably
different. This shows how statewide statistics can hide the challenges
that individual communities face when looking for employment.
""")

st.divider()

st.header("Data Sources and References")

st.markdown("""
**Primary Dataset**

- California Employment Development Department (EDD).
  Labor Force and Unemployment Data, Annual Averages.
- [Download California Unemployment Dataset](
  https://publish.data.ca.gov/dataset/74b655ae-6158-41ab-81ef-a02984a17cc1/resource/0d49b0b6-a012-4041-82cb-acebd0d3e8b4/download/laborforceandunemployment_annual_202668.csv)
- [California Labor Market Information](https://labormarketinfo.edd.ca.gov/)

**Contextual Dataset**

- U.S. Bureau of Labor Statistics. Unemployment Rate,
  Not Seasonally Adjusted, retrieved through FRED.
- [National Unemployment Dataset](https://fred.stlouisfed.org/series/UNRATENSA)

**Visualization Credits**

All visualizations in this article were created by Sidhant Burela
using Python, Pandas, and Altair.

- Central visualization: California EDD data.
- California vs. United States: California EDD and BLS data.
- County unemployment comparison: California EDD data.
""")

st.markdown(
    "[View the Python code used to create all visualizations]"
    "(https://github.com/sidburela/is445-final-3.1-sburela2/blob/main/app.py)"
)
