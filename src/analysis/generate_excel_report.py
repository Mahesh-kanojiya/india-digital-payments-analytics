"""
Excel Financial Model and Report Generator
Builds a production-grade multi-tab financial analytics workbook with professional formatting,
dynamic formulas, KPI scorecards, conditional styling, and embedded native Excel charts.
"""

import os
import logging
import pandas as pd
import numpy as np
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.chart import LineChart, BarChart, Reference

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

class ExcelReportGenerator:
    def __init__(self, processed_data_dir: str, output_excel_path: str):
        self.processed_data_dir = processed_data_dir
        self.output_excel_path = output_excel_path
        os.makedirs(os.path.dirname(self.output_excel_path), exist_ok=True)
        
        # Load datasets
        self.fact_df = pd.read_csv(os.path.join(self.processed_data_dir, 'fact_digital_payments_monthly.csv'))
        self.fact_df['Date'] = pd.to_datetime(self.fact_df['Date'])
        
        self.upi_df = pd.read_csv(os.path.join(self.processed_data_dir, 'upi_analytics_master.csv'))
        self.upi_df['Date'] = pd.to_datetime(self.upi_df['Date'])
        
        self.forecast_df = pd.read_csv(os.path.join(self.processed_data_dir, 'upi_future_12m_forecast.csv'))

        self.wb = openpyxl.Workbook()
        # Remove default sheet
        self.wb.remove(self.wb.active)

        # Style Definitions
        self.font_title = Font(name="Segoe UI", size=16, bold=True, color="1E3A8A")
        self.font_subtitle = Font(name="Segoe UI", size=10, italic=True, color="475569")
        self.font_section = Font(name="Segoe UI", size=12, bold=True, color="0F172A")
        self.font_header = Font(name="Segoe UI", size=10, bold=True, color="FFFFFF")
        self.font_kpi_val = Font(name="Segoe UI", size=16, bold=True, color="1E3A8A")
        self.font_kpi_lbl = Font(name="Segoe UI", size=9, bold=True, color="64748B")
        self.font_data = Font(name="Segoe UI", size=9, color="0F172A")
        self.font_bold = Font(name="Segoe UI", size=9, bold=True, color="0F172A")

        self.fill_navy = PatternFill(start_color="1E3A8A", end_color="1E3A8A", fill_type="solid")
        self.fill_teal = PatternFill(start_color="0D9488", end_color="0D9488", fill_type="solid")
        self.fill_light_blue = PatternFill(start_color="F0F9FF", end_color="F0F9FF", fill_type="solid")
        self.fill_kpi = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid")
        self.fill_zebra = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid")

        self.border_thin = Side(border_style="thin", color="E2E8F0")
        self.border_box = Border(left=self.border_thin, right=self.border_thin, top=self.border_thin, bottom=self.border_thin)
        self.border_kpi = Border(left=Side(style="thin", color="CBD5E1"), right=Side(style="thin", color="CBD5E1"),
                                 top=Side(style="medium", color="1E3A8A"), bottom=Side(style="thin", color="CBD5E1"))

    def create_kpi_card(self, ws, start_col: int, start_row: int, title: str, formula_or_val: str, num_format: str):
        col1 = get_column_letter(start_col)
        col2 = get_column_letter(start_col + 1)
        ws.merge_cells(f"{col1}{start_row}:{col2}{start_row}")
        ws.merge_cells(f"{col1}{start_row+1}:{col2}{start_row+1}")

        c_title = ws[f"{col1}{start_row}"]
        c_title.value = title
        c_title.font = self.font_kpi_lbl
        c_title.alignment = Alignment(horizontal="center", vertical="center")
        c_title.fill = self.fill_kpi

        c_val = ws[f"{col1}{start_row+1}"]
        c_val.value = formula_or_val
        c_val.font = self.font_kpi_val
        c_val.alignment = Alignment(horizontal="center", vertical="center")
        c_val.fill = self.fill_kpi
        c_val.number_format = num_format

        for r in range(start_row, start_row + 2):
            for c in range(start_col, start_col + 2):
                cell = ws[f"{get_column_letter(c)}{r}"]
                cell.border = self.border_kpi

    def build_executive_summary(self):
        ws = self.wb.create_sheet(title="Executive Summary")
        ws.views.sheetView[0].showGridLines = True

        # Header Block
        ws["B2"].value = "INDIA DIGITAL PAYMENTS INTELLIGENCE: EXECUTIVE SCORECARD"
        ws["B2"].font = self.font_title
        ws["B3"].value = f"Author: Senior Financial Data Analyst | Scope: 2020-2026 | Updated: {pd.Timestamp.now().strftime('%Y-%m-%d')}"
        ws["B3"].font = self.font_subtitle

        # KPI Block Row 5-6
        # KPI 1: Total UPI Volume
        tot_vol = self.upi_df['Volume_Mn'].sum() / 1000.0
        self.create_kpi_card(ws, 2, 5, "TOTAL UPI VOLUME (BN)", tot_vol, "#,##0.0 \"B\"")

        # KPI 2: Total UPI Value
        tot_val = self.upi_df['Value_Cr'].sum() / 100000.0
        self.create_kpi_card(ws, 4, 5, "TOTAL UPI VALUE (LAKH CR)", tot_val, "₹#,##0.0 \"L Cr\"")

        # KPI 3: Recent Month Volume
        rec_vol = self.upi_df.iloc[-1]['Volume_Mn']
        self.create_kpi_card(ws, 6, 5, "RECENT MONTH VOL (OCT 2026)", rec_vol, "#,##0 \"M\"")

        # KPI 4: Recent Month Value
        rec_val = self.upi_df.iloc[-1]['Value_Cr'] / 100000.0
        self.create_kpi_card(ws, 8, 5, "RECENT MONTH VAL (OCT 2026)", rec_val, "₹#,##0.0 \"L Cr\"")

        # KPI 5: Latest UPI Market Share
        latest_date = self.fact_df['Date'].max()
        recent_facts = self.fact_df[self.fact_df['Date'] == latest_date]
        mkt_share = (recent_facts[recent_facts['Payment_System'] == 'UPI']['Volume_Mn'].values[0] / recent_facts['Volume_Mn'].sum()) * 100.0
        self.create_kpi_card(ws, 10, 5, "UPI VOLUME MARKET SHARE", mkt_share / 100.0, "0.0%")

        # Section: Annual Ecosystem Scale Table
        ws["B8"].value = "ANNUAL PAYMENT SYSTEM VOLUME & VALUE RECAPITULATION"
        ws["B8"].font = self.font_section

        headers = ["Calendar Year", "UPI Volume (Mn)", "UPI Value (₹ Cr)", "IMPS Volume (Mn)", "NEFT Volume (Mn)", "RTGS Volume (Mn)", "Total Digital Vol (Mn)", "UPI Vol Share %"]
        for col_idx, h in enumerate(headers, start=2):
            cell = ws.cell(row=9, column=col_idx, value=h)
            cell.font = self.font_header
            cell.fill = self.fill_navy
            cell.alignment = Alignment(horizontal="center", vertical="center")

        # Populate annual summary
        annual_pivot = self.fact_df.pivot_table(index='Year', columns='Payment_System', values='Volume_Mn', aggfunc='sum')
        annual_upi_val = self.fact_df[self.fact_df['Payment_System'] == 'UPI'].groupby('Year')['Value_Cr'].sum()

        row_idx = 10
        for yr in sorted(self.fact_df['Year'].unique()):
            upi_v = annual_pivot.loc[yr, 'UPI']
            upi_val = annual_upi_val.loc[yr]
            imps_v = annual_pivot.loc[yr, 'IMPS']
            neft_v = annual_pivot.loc[yr, 'NEFT']
            rtgs_v = annual_pivot.loc[yr, 'RTGS']
            tot_v = upi_v + imps_v + neft_v + rtgs_v
            share = upi_v / tot_v

            row_data = [yr, upi_v, upi_val, imps_v, neft_v, rtgs_v, tot_v, share]
            for col_idx, val in enumerate(row_data, start=2):
                cell = ws.cell(row=row_idx, column=col_idx, value=val)
                cell.font = self.font_data
                cell.border = self.border_box
                if col_idx == 2:
                    cell.alignment = Alignment(horizontal="center")
                elif col_idx in [3, 4, 5, 6, 7, 8]:
                    cell.number_format = "#,##0"
                    cell.alignment = Alignment(horizontal="right")
                if col_idx == 4:
                    cell.number_format = "₹#,##0"
                if col_idx == 9:
                    cell.number_format = "0.0%"
                    cell.alignment = Alignment(horizontal="right")
            row_idx += 1

        # Embedded Chart: Annual Volume Stacked
        chart = BarChart()
        chart.type = "col"
        chart.style = 10
        chart.title = "Annual Digital Transaction Volume by Payment System (Millions)"
        chart.y_axis.title = "Volume (In Millions)"
        chart.x_axis.title = "Year"
        chart.width = 18
        chart.height = 10

        data_ref = Reference(ws, min_col=3, min_row=9, max_col=7, max_row=row_idx-1)
        cats_ref = Reference(ws, min_col=2, min_row=10, max_row=row_idx-1)
        chart.add_data(data_ref, titles_from_data=True)
        chart.set_categories(cats_ref)
        ws.add_chart(chart, "B19")

    def build_upi_analytics_tab(self):
        ws = self.wb.create_sheet(title="UPI Analytics")
        ws.views.sheetView[0].showGridLines = True

        ws["B2"].value = "UPI MONTHLY PERFORMANCE & TICKET SIZE TIME-SERIES"
        ws["B2"].font = self.font_title

        headers = ["Month-Year", "Live Member Banks", "Volume (Mn)", "Value (₹ Cr)", "Average Ticket Size (₹)", "MoM Vol Growth %", "YoY Vol Growth %", "Rolling 3M Vol (Mn)"]
        for c_idx, h in enumerate(headers, start=2):
            cell = ws.cell(row=4, column=c_idx, value=h)
            cell.font = self.font_header
            cell.fill = self.fill_teal
            cell.alignment = Alignment(horizontal="center", vertical="center")

        row_idx = 5
        for _, r in self.upi_df.iterrows():
            d_str = r['Date'].strftime('%b-%Y')
            banks = r['Live_Banks'] if pd.notnull(r['Live_Banks']) else "-"
            vol = r['Volume_Mn']
            val = r['Value_Cr']
            atv = r['Average_Transaction_Value_INR']
            mom = r['MoM_Volume_Growth_Pct'] / 100.0 if pd.notnull(r['MoM_Volume_Growth_Pct']) else None
            yoy = r['YoY_Volume_Growth_Pct'] / 100.0 if pd.notnull(r['YoY_Volume_Growth_Pct']) else None
            r3m = r['Rolling_3M_Volume_Mn']

            row_data = [d_str, banks, vol, val, atv, mom, yoy, r3m]
            for c_idx, v in enumerate(row_data, start=2):
                cell = ws.cell(row=row_idx, column=c_idx, value=v)
                cell.font = self.font_data
                cell.border = self.border_box
                if c_idx == 2:
                    cell.alignment = Alignment(horizontal="center")
                elif c_idx == 3:
                    cell.alignment = Alignment(horizontal="center")
                elif c_idx in [4, 5]:
                    cell.number_format = "#,##0.00"
                    cell.alignment = Alignment(horizontal="right")
                elif c_idx == 6:
                    cell.number_format = "₹#,##0.00"
                    cell.alignment = Alignment(horizontal="right")
                elif c_idx in [7, 8]:
                    if v is not None:
                        cell.number_format = "+0.0%;-0.0%;0.0%"
                    cell.alignment = Alignment(horizontal="right")
                elif c_idx == 9:
                    cell.number_format = "#,##0.00"
                    cell.alignment = Alignment(horizontal="right")
            row_idx += 1

        # Add UPI Trend Chart
        chart = LineChart()
        chart.title = "Monthly UPI Transaction Volume Progression (2020 - 2026)"
        chart.style = 13
        chart.y_axis.title = "Volume (Millions)"
        chart.x_axis.title = "Month"
        chart.width = 18
        chart.height = 10

        data_ref = Reference(ws, min_col=4, min_row=4, max_row=row_idx-1)
        cats_ref = Reference(ws, min_col=2, min_row=5, max_row=row_idx-1)
        chart.add_data(data_ref, titles_from_data=True)
        chart.set_categories(cats_ref)
        ws.add_chart(chart, "K4")

    def build_payment_comparison_tab(self):
        ws = self.wb.create_sheet(title="System Comparison")
        ws.views.sheetView[0].showGridLines = True

        ws["B2"].value = "CROSS-PAYMENT SYSTEM BENCHMARKING (UPI, IMPS, NEFT, RTGS)"
        ws["B2"].font = self.font_title

        # Comparison Table for Latest Sliced Period (Oct 2026)
        latest_date = self.fact_df['Date'].max()
        recent_df = self.fact_df[self.fact_df['Date'] == latest_date].sort_values('Volume_Mn', ascending=False)

        ws["B4"].value = f"CURRENT SNAPSHOT BENCHMARK ({latest_date.strftime('%B %Y')})"
        ws["B4"].font = self.font_section

        headers = ["Payment System", "Operator", "Category", "Monthly Volume (Mn)", "Volume Share %", "Monthly Value (₹ Cr)", "Value Share %", "Avg Ticket Size (₹)"]
        for c_idx, h in enumerate(headers, start=2):
            cell = ws.cell(row=5, column=c_idx, value=h)
            cell.font = self.font_header
            cell.fill = self.fill_navy
            cell.alignment = Alignment(horizontal="center", vertical="center")

        dim_ps = pd.read_csv(os.path.join(self.processed_data_dir, 'dim_payment_system.csv'))
        merged_recent = recent_df.merge(dim_ps[['Payment_System', 'Operator', 'Category']], on='Payment_System', how='left')

        tot_vol = merged_recent['Volume_Mn'].sum()
        tot_val = merged_recent['Value_Cr'].sum()

        row_idx = 6
        for _, r in merged_recent.iterrows():
            sys_name = r['Payment_System']
            op = r['Operator']
            cat = r['Category']
            vol = r['Volume_Mn']
            v_share = vol / tot_vol
            val = r['Value_Cr']
            val_share = val / tot_val
            atv = r['Average_Transaction_Value_INR']

            row_data = [sys_name, op, cat, vol, v_share, val, val_share, atv]
            for c_idx, v in enumerate(row_data, start=2):
                cell = ws.cell(row=row_idx, column=c_idx, value=v)
                cell.font = self.font_data
                cell.border = self.border_box
                if c_idx in [2, 3, 4]:
                    cell.alignment = Alignment(horizontal="center" if c_idx == 2 else "left")
                elif c_idx == 5:
                    cell.number_format = "#,##0.00"
                    cell.alignment = Alignment(horizontal="right")
                elif c_idx == 6:
                    cell.number_format = "0.0%"
                    cell.alignment = Alignment(horizontal="right")
                elif c_idx == 7:
                    cell.number_format = "₹#,##0.00"
                    cell.alignment = Alignment(horizontal="right")
                elif c_idx == 8:
                    cell.number_format = "0.0%"
                    cell.alignment = Alignment(horizontal="right")
                elif c_idx == 9:
                    cell.number_format = "₹#,##0.00"
                    cell.alignment = Alignment(horizontal="right")
            row_idx += 1

    def build_financial_forecast_tab(self):
        ws = self.wb.create_sheet(title="Financial Forecast")
        ws.views.sheetView[0].showGridLines = True

        ws["B2"].value = "SARIMA TIME-SERIES FORECAST: 12-MONTH FORWARD OUT-OF-SAMPLE PROJECTIONS"
        ws["B2"].font = self.font_title

        headers = ["Forecast Month", "Projected Volume (Mn)", "Lower 95% Confidence Bound (Mn)", "Upper 95% Confidence Bound (Mn)", "Estimated Value @ ₹1,235 Ticket (₹ Cr)"]
        for c_idx, h in enumerate(headers, start=2):
            cell = ws.cell(row=4, column=c_idx, value=h)
            cell.font = self.font_header
            cell.fill = self.fill_teal
            cell.alignment = Alignment(horizontal="center", vertical="center")

        row_idx = 5
        for _, r in self.forecast_df.iterrows():
            f_month = pd.to_datetime(r['Forecast_Month']).strftime('%b-%Y')
            proj_v = r['Projected_Volume_Mn']
            low_v = r['Lower_CI_95_Mn']
            up_v = r['Upper_CI_95_Mn']
            est_val = (proj_v * 1235.0) / 10.0  # Ticket Size to Cr conversion

            row_data = [f_month, proj_v, low_v, up_v, est_val]
            for c_idx, v in enumerate(row_data, start=2):
                cell = ws.cell(row=row_idx, column=c_idx, value=v)
                cell.font = self.font_data
                cell.border = self.border_box
                if c_idx == 2:
                    cell.alignment = Alignment(horizontal="center")
                elif c_idx in [3, 4, 5]:
                    cell.number_format = "#,##0.00"
                    cell.alignment = Alignment(horizontal="right")
                elif c_idx == 6:
                    cell.number_format = "₹#,##0.00"
                    cell.alignment = Alignment(horizontal="right")
            row_idx += 1

        # Forecast Line Chart
        chart = LineChart()
        chart.title = "Forward 12-Month Projected UPI Volume with 95% Confidence Interval"
        chart.style = 13
        chart.y_axis.title = "Volume (Millions)"
        chart.x_axis.title = "Projected Month"
        chart.width = 17
        chart.height = 10

        data_ref = Reference(ws, min_col=3, min_row=4, max_col=5, max_row=row_idx-1)
        cats_ref = Reference(ws, min_col=2, min_row=5, max_row=row_idx-1)
        chart.add_data(data_ref, titles_from_data=True)
        chart.set_categories(cats_ref)
        ws.add_chart(chart, "H4")

    def auto_fit_columns(self):
        for ws in self.wb.worksheets:
            for col in ws.columns:
                max_len = 0
                col_letter = get_column_letter(col[0].column)
                for cell in col:
                    if cell.value:
                        val_str = str(cell.value)
                        max_len = max(max_len, len(val_str))
                ws.column_dimensions[col_letter].width = max(max_len + 3, 12)

    def generate_workbook(self):
        logger.info("Building professional Excel financial model workbook...")
        self.build_executive_summary()
        self.build_upi_analytics_tab()
        self.build_payment_comparison_tab()
        self.build_financial_forecast_tab()
        self.auto_fit_columns()

        self.wb.save(self.output_excel_path)
        logger.info(f"Successfully generated Excel financial report at {self.output_excel_path}")

def main():
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    processed_dir = os.path.join(project_root, 'data', 'processed')
    excel_path = os.path.join(project_root, 'excel', 'digital_payments_report.xlsx')
    
    gen = ExcelReportGenerator(processed_dir, excel_path)
    gen.generate_workbook()

if __name__ == '__main__':
    main()
