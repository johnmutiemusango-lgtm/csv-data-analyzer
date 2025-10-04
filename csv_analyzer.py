import argparse
import os
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from datetime import datetime

# ---------------------------
# CSV / Excel Data Analyzer
# ---------------------------

def analyze_data(input_file, output_name):
    # Create output directories
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_dir = os.path.join("reports", f"{output_name}_{timestamp}")
    assets_dir = os.path.join(report_dir, "assets")
    os.makedirs(assets_dir, exist_ok=True)

    print(f"\nAnalyzing {input_file} ...")

    # Read file (CSV or Excel)
    if input_file.endswith(".csv"):
        df = pd.read_csv(input_file)
    else:
        df = pd.read_excel(input_file)

    # Basic info
    rows, cols = df.shape
    summary = f"<h2>Dataset Summary</h2><p>Rows: {rows}<br>Columns: {cols}</p>"

    # Missing values
    missing = df.isnull().sum().sort_values(ascending=False)
    missing_table = missing.to_frame(name="Missing Values")
    summary += "<h3>Missing Values</h3>" + missing_table.to_html()

    # Summary statistics
    desc = df.describe(include='all').transpose()
    summary += "<h3>Summary Statistics</h3>" + desc.to_html()

    # Visualizations
    plt.style.use("seaborn-v0_8")

    # Numeric columns
    numeric_cols = df.select_dtypes(include=['number']).columns
    for col in numeric_cols:
        plt.figure(figsize=(6,4))
        sns.histplot(df[col].dropna(), kde=True)
        plt.title(f"Distribution of {col}")
        plt.tight_layout()
        img_path = os.path.join(assets_dir, f"{col}_hist.png")
        plt.savefig(img_path)
        plt.close()

    # Correlation heatmap
    if len(numeric_cols) >= 2:
        plt.figure(figsize=(8,6))
        sns.heatmap(df[numeric_cols].corr(), annot=True, cmap="coolwarm", fmt=".2f")
        plt.title("Correlation Heatmap")
        heatmap_path = os.path.join(assets_dir, "correlation_heatmap.png")
        plt.savefig(heatmap_path)
        plt.close()

    # Create HTML report
    report_html = f"""
    <html>
    <head>
        <title>Data Analysis Report - {output_name}</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; }}
            h1 {{ color: #2E86C1; }}
            img {{ margin: 10px 0; border-radius: 8px; max-width: 100%; }}
        </style>
    </head>
    <body>
        <h1>Data Analysis Report</h1>
        <p><b>Input File:</b> {input_file}</p>
        {summary}
        <h3>Charts</h3>
    """

    # Add all images
    for img_file in os.listdir(assets_dir):
        report_html += f'<img src="assets/{img_file}" alt="{img_file}"><br>'

    report_html += "</body></html>"

    report_path = os.path.join(report_dir, "report.html")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report_html)

    print(f"\n✅ Report generated: {os.path.abspath(report_path)}")
    print(f"📁 Charts saved in: {os.path.abspath(assets_dir)}")

def main():
    parser = argparse.ArgumentParser(description="Analyze CSV or Excel files and generate reports.")
    parser.add_argument("-i", "--input", required=True, help="Input file path (.csv or .xlsx)")
    parser.add_argument("-o", "--output", default="data_report", help="Output report name")
    args = parser.parse_args()

    analyze_data(args.input, args.output)

if __name__ == "__main__":
    main()
