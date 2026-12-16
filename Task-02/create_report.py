"""Create a simple two-page visual report from the Sample Superstore CSV."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.ticker import FuncFormatter


HERE = Path(__file__).resolve().parent
DATA_FILE = HERE / "Sample-Superstore.csv"
OUTPUT_FILE = HERE.parent / "pdf" / "Task_2_Superstore_Visual_Report.pdf"

NAVY = "#16324F"
BLUE = "#3B82A0"
TEAL = "#2A9D8F"
ORANGE = "#E9A23B"
RED = "#C85C54"
INK = "#253247"
MUTED = "#68778A"
PAPER = "#F4F7FA"
WHITE = "#FFFFFF"
GRID = "#DCE4EC"


def money_thousands(value, _position=None):
    return f"${value / 1000:,.0f}K"


def add_header(fig, title, subtitle):
    fig.text(0.065, 0.945, title, fontsize=23, weight="bold", color=NAVY)
    fig.text(0.067, 0.908, subtitle, fontsize=10, color=MUTED)
    fig.add_artist(plt.Line2D([0.065, 0.935], [0.885, 0.885], color=TEAL, lw=2.5))


def add_card(fig, x, label, value, note):
    card = fig.add_axes([x, 0.755, 0.205, 0.105])
    card.set_facecolor(WHITE)
    for spine in card.spines.values():
        spine.set_color(GRID)
    card.set_xticks([])
    card.set_yticks([])
    card.text(0.08, 0.76, label.upper(), transform=card.transAxes,
              fontsize=8, weight="bold", color=MUTED)
    card.text(0.08, 0.37, value, transform=card.transAxes,
              fontsize=17, weight="bold", color=NAVY)
    card.text(0.08, 0.12, note, transform=card.transAxes,
              fontsize=7.5, color=MUTED)


def add_footer(fig, page_number):
    source = fig.text(0.065, 0.035,
                      "Source: Sample Superstore public CSV mirror | Margin = total profit / total sales",
                      fontsize=7.2, color=MUTED)
    source.set_url("https://raw.githubusercontent.com/mikemooreviz/superstore/master/superstore.csv")
    fig.text(0.935, 0.035, f"{page_number} / 2", ha="right",
             fontsize=7.2, color=MUTED)


def main():
    if not DATA_FILE.exists():
        raise FileNotFoundError(f"Put Sample-Superstore.csv beside this script: {DATA_FILE}")

    df = pd.read_csv(DATA_FILE, encoding="utf-8-sig")
    df.columns = df.columns.str.replace("\ufeff", "", regex=False).str.strip()
    df["Order Date"] = pd.to_datetime(df["Order Date"], errors="coerce")
    df["Ship Date"] = pd.to_datetime(df["Ship Date"], errors="coerce")

    sales_total = df["Sales"].sum()
    profit_total = df["Profit"].sum()
    total_margin = profit_total / sales_total
    duplicates = int(df.duplicated().sum())

    df["Year"] = df["Order Date"].dt.year
    yearly = df.groupby("Year", as_index=True)[["Sales", "Profit"]].sum()
    category = df.groupby("Category")[["Sales", "Profit"]].sum()
    category["Margin"] = category["Profit"] / category["Sales"]
    subcategory = df.groupby("Sub-Category")[["Sales", "Profit"]].sum().sort_values("Profit")
    region = df.groupby("Region")[["Sales", "Profit"]].sum()
    region["Margin"] = region["Profit"] / region["Sales"]

    first_year = int(yearly.index.min())
    last_year = int(yearly.index.max())
    sales_growth = yearly.loc[last_year, "Sales"] / yearly.loc[first_year, "Sales"] - 1
    profit_growth = yearly.loc[last_year, "Profit"] / yearly.loc[first_year, "Profit"] - 1

    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "axes.labelcolor": MUTED,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
    })

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with PdfPages(OUTPUT_FILE, metadata={
        "Title": "Sample Superstore Sales and Profitability",
        "Author": "Data Analysis Task 2",
        "Subject": "Two-page visual report on sales and profit patterns",
    }) as pdf:
        # Page 1: the overall performance story
        fig = plt.figure(figsize=(12, 8.5), facecolor=PAPER)
        add_header(fig, "Sales grew 51%; profit grew 89%",
                   f"Sample Superstore | {first_year}-{last_year} | A quick view of revenue and profitability")

        add_card(fig, 0.065, "Total sales", f"${sales_total / 1_000_000:.2f}M", "Across all order lines")
        add_card(fig, 0.29, "Total profit", f"${profit_total / 1_000:.1f}K", "Positive overall")
        add_card(fig, 0.515, "Profit margin", f"{total_margin:.1%}", "Total profit divided by sales")
        add_card(fig, 0.74, "Order lines", f"{len(df):,}", f"{duplicates:,} exact duplicates found")

        sales_ax = fig.add_axes([0.075, 0.435, 0.39, 0.245])
        years = yearly.index.astype(int).tolist()
        sales_values = yearly["Sales"].values
        sales_ax.plot(years, sales_values, color=BLUE, marker="o", lw=2.5, ms=6)
        sales_ax.set_title("Sales by year", loc="left", fontsize=12, weight="bold", color=NAVY, pad=10)
        sales_ax.yaxis.set_major_formatter(FuncFormatter(money_thousands))
        sales_ax.set_xticks(years)
        sales_ax.grid(axis="y", color=GRID, lw=0.8)
        sales_ax.spines[["top", "right", "left"]].set_visible(False)
        sales_ax.spines["bottom"].set_color(GRID)
        sales_ax.tick_params(axis="y", length=0, labelsize=8)
        sales_ax.tick_params(axis="x", length=0, labelsize=8)
        for year, value in zip(years, sales_values):
            sales_ax.annotate(f"${value / 1000:,.0f}K", (year, value), xytext=(0, 8),
                              textcoords="offset points", ha="center", fontsize=7.5, color=INK)

        profit_ax = fig.add_axes([0.535, 0.435, 0.39, 0.245])
        profit_values = yearly["Profit"].values
        profit_ax.plot(years, profit_values, color=TEAL, marker="o", lw=2.5, ms=6)
        profit_ax.set_title("Profit by year", loc="left", fontsize=12, weight="bold", color=NAVY, pad=10)
        profit_ax.yaxis.set_major_formatter(FuncFormatter(money_thousands))
        profit_ax.set_xticks(years)
        profit_ax.grid(axis="y", color=GRID, lw=0.8)
        profit_ax.spines[["top", "right", "left"]].set_visible(False)
        profit_ax.spines["bottom"].set_color(GRID)
        profit_ax.tick_params(axis="y", length=0, labelsize=8)
        profit_ax.tick_params(axis="x", length=0, labelsize=8)
        for year, value in zip(years, profit_values):
            profit_ax.annotate(f"${value / 1000:,.0f}K", (year, value), xytext=(0, 8),
                               textcoords="offset points", ha="center", fontsize=7.5, color=INK)

        cat_ax = fig.add_axes([0.08, 0.14, 0.40, 0.22])
        cat_sorted = category.sort_values("Margin")
        cat_colors = [ORANGE if name == "Furniture" else TEAL for name in cat_sorted.index]
        bars = cat_ax.barh(cat_sorted.index, cat_sorted["Margin"] * 100, color=cat_colors, height=0.56)
        cat_ax.set_title("Profit margin by category", loc="left", fontsize=12, weight="bold", color=NAVY, pad=8)
        cat_ax.set_xlim(0, 21)
        cat_ax.set_xlabel("Profit as a share of sales", fontsize=8)
        cat_ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _p: f"{x:.0f}%"))
        cat_ax.grid(axis="x", color=GRID, lw=0.8)
        cat_ax.set_axisbelow(True)
        cat_ax.spines[:].set_visible(False)
        cat_ax.tick_params(axis="both", length=0, labelsize=8)
        for bar, value in zip(bars, cat_sorted["Margin"] * 100):
            cat_ax.text(value + 0.35, bar.get_y() + bar.get_height() / 2,
                        f"{value:.1f}%", va="center", fontsize=8, color=INK)

        insight = fig.add_axes([0.535, 0.13, 0.39, 0.24])
        insight.set_facecolor(WHITE)
        for spine in insight.spines.values():
            spine.set_color(GRID)
        insight.set_xticks([])
        insight.set_yticks([])
        insight.text(0.06, 0.86, "THE STORY", transform=insight.transAxes,
                     fontsize=9, weight="bold", color=TEAL)
        insight.text(0.06, 0.66,
                     f"From {first_year} to {last_year}, sales rose {sales_growth:.0%} and profit rose {profit_growth:.0%}.",
                     transform=insight.transAxes, fontsize=10.3, weight="bold", color=NAVY, wrap=True)
        insight.text(0.06, 0.39,
                     "Technology and Office Supplies each kept about 17 cents of profit per sales dollar. Furniture kept about 2.5 cents.",
                     transform=insight.transAxes, fontsize=9, color=INK, wrap=True, linespacing=1.35)
        insight.text(0.06, 0.10,
                     "Takeaway: revenue growth is broad, but profit performance differs by category.",
                     transform=insight.transAxes, fontsize=8.5, color=MUTED, wrap=True)

        add_footer(fig, 1)
        pdf.savefig(fig, facecolor=fig.get_facecolor())
        plt.close(fig)

        # Page 2: show where profitability is strongest and weakest
        fig = plt.figure(figsize=(12, 8.5), facecolor=PAPER)
        add_header(fig, "Profit is uneven across products and regions",
                   "The overall result is positive, while a few areas deserve a closer look")

        sub_ax = fig.add_axes([0.10, 0.17, 0.43, 0.65])
        sub_colors = [RED if value < 0 else TEAL for value in subcategory["Profit"]]
        sub_bars = sub_ax.barh(subcategory.index, subcategory["Profit"] / 1000,
                               color=sub_colors, height=0.68)
        sub_ax.axvline(0, color=INK, lw=0.9)
        sub_ax.set_title("Profit by sub-category", loc="left", fontsize=13, weight="bold", color=NAVY, pad=12)
        sub_ax.set_xlabel("Profit ($ thousands)", fontsize=8)
        sub_ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _p: f"${x:,.0f}K"))
        sub_ax.grid(axis="x", color=GRID, lw=0.8)
        sub_ax.set_axisbelow(True)
        sub_ax.spines[:].set_visible(False)
        sub_ax.tick_params(axis="y", length=0, labelsize=8)
        sub_ax.tick_params(axis="x", length=0, labelsize=8)
        for bar, value in zip(sub_bars, subcategory["Profit"] / 1000):
            x = value + 1.2 if value >= 0 else value - 2.2
            sub_ax.text(x, bar.get_y() + bar.get_height() / 2,
                        f"${value:,.1f}K", va="center",
                        ha="left" if value >= 0 else "right", fontsize=7.5, color=INK)
        sub_ax.set_xlim(float(subcategory["Profit"].min() / 1000 - 15),
                        float(subcategory["Profit"].max() / 1000 + 9))

        region_ax = fig.add_axes([0.62, 0.54, 0.31, 0.28])
        region_sorted = region.sort_values("Margin")
        reg_bars = region_ax.barh(region_sorted.index, region_sorted["Margin"] * 100,
                                  color=BLUE, height=0.55)
        region_ax.set_title("Profit margin by region", loc="left", fontsize=12,
                            weight="bold", color=NAVY, pad=10)
        region_ax.set_xlim(0, 18)
        region_ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _p: f"{x:.0f}%"))
        region_ax.grid(axis="x", color=GRID, lw=0.8)
        region_ax.set_axisbelow(True)
        region_ax.spines[:].set_visible(False)
        region_ax.tick_params(axis="both", length=0, labelsize=8)
        for bar, value in zip(reg_bars, region_sorted["Margin"] * 100):
            region_ax.text(value + 0.25, bar.get_y() + bar.get_height() / 2,
                           f"{value:.1f}%", va="center", fontsize=8, color=INK)

        story = fig.add_axes([0.60, 0.17, 0.34, 0.30])
        story.set_facecolor(WHITE)
        for spine in story.spines.values():
            spine.set_color(GRID)
        story.set_xticks([])
        story.set_yticks([])
        table_profit = float(subcategory.loc["Tables", "Profit"])
        table_sales = float(subcategory.loc["Tables", "Sales"])
        table_margin = table_profit / table_sales
        central_margin = float(region.loc["Central", "Margin"])
        west_margin = float(region.loc["West", "Margin"])
        story.text(0.06, 0.86, "WHAT TO INVESTIGATE", transform=story.transAxes,
                   fontsize=9, weight="bold", color=TEAL)
        story.text(0.06, 0.66,
                   f"Tables: ${table_sales / 1000:.0f}K sales,\nbut -${abs(table_profit) / 1000:.1f}K profit\n({table_margin:.1%} margin).",
                   transform=story.transAxes, fontsize=9.1, color=NAVY, linespacing=1.3)
        story.text(0.06, 0.38,
                   f"Central margin: {central_margin:.1%}\nWest margin: {west_margin:.1%}",
                   transform=story.transAxes, fontsize=9.1, color=NAVY, linespacing=1.3)
        story.text(0.06, 0.10,
                   "Next: review table pricing, discounts,\nand product mix. Compare Central\norders with stronger regions.",
                   transform=story.transAxes, fontsize=7.8, color=MUTED, linespacing=1.2)

        fig.text(0.10, 0.105,
                 "Readout: focus the next review on loss-making sub-categories and the lower-margin Central region.",
                 fontsize=9, weight="bold", color=NAVY)
        fig.text(0.10, 0.075,
                 "These are descriptive patterns; the dataset does not establish why margins differ.",
                 fontsize=8, color=MUTED)

        add_footer(fig, 2)
        pdf.savefig(fig, facecolor=fig.get_facecolor())
        plt.close(fig)

    print(f"Created: {OUTPUT_FILE}")
    print(f"Rows: {len(df):,} | Sales: ${sales_total:,.2f} | Profit: ${profit_total:,.2f}")
    print(f"Duplicates found: {duplicates}")


if __name__ == "__main__":
    main()
