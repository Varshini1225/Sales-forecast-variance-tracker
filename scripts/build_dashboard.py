"""
Excel Dashboard Generator for Sales Forecast & Variance Tracker
Uses openpyxl to generate a 4-tab executive dashboard:
- Tab 1: Executive Summary (KPI cards & key insights)
- Tab 2: Forecast vs Actual (Full time series table & Line Chart)
- Tab 3: Variance Report (Detailed test month flags & conditional formatting)
- Tab 4: Regional & Category Breakdown (Dimensional tables & Bar Chart)
"""

import os
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.chart import LineChart, BarChart, Reference
from openpyxl.formatting.rule import CellIsRule

class ForecastDashboardBuilder:
    def __init__(self, output_path):
        self.output_path = output_path
        self.wb = openpyxl.Workbook()
        self.wb.remove(self.wb.active)  # Remove default sheet

        # Professional Palette (Matches Project 1)
        self.NAVY_HEADER = "1E293B"       # Dark Slate Navy
        self.BLUE_ACCENT = "2563EB"       # Royal Blue
        self.LIGHT_BG = "F8FAFC"          # Light Slate BG
        self.HEADER_BG = "F1F5F9"          # Table Header Gray
        self.GREEN_TEXT = "047857"        # Emerald Green
        self.GREEN_BG = "D1FAE5"          # Light Emerald
        self.RED_TEXT = "B91C1C"          # Crimson Red
        self.RED_BG = "FEE2E2"            # Light Crimson / Outlier
        self.WHITE = "FFFFFF"
        self.BORDER_COLOR = "CBD5E1"

        # Fonts & Fills
        self.font_title = Font(name="Calibri", size=16, bold=True, color=self.WHITE)
        self.font_subtitle = Font(name="Calibri", size=11, italic=True, color=self.WHITE)
        self.font_header = Font(name="Calibri", size=11, bold=True, color=self.WHITE)
        self.font_sub_header = Font(name="Calibri", size=11, bold=True, color=self.NAVY_HEADER)
        self.font_card_num = Font(name="Calibri", size=18, bold=True, color=self.BLUE_ACCENT)
        self.font_card_lbl = Font(name="Calibri", size=9, bold=True, color="64748B")
        self.font_bold = Font(name="Calibri", size=11, bold=True)
        self.font_regular = Font(name="Calibri", size=11)

        self.fill_title = PatternFill(start_color=self.NAVY_HEADER, end_color=self.NAVY_HEADER, fill_type="solid")
        self.fill_header = PatternFill(start_color=self.NAVY_HEADER, end_color=self.NAVY_HEADER, fill_type="solid")
        self.fill_sub_header = PatternFill(start_color=self.HEADER_BG, end_color=self.HEADER_BG, fill_type="solid")
        self.fill_card = PatternFill(start_color=self.LIGHT_BG, end_color=self.LIGHT_BG, fill_type="solid")

        self.thin_border = Border(
            left=Side(style='thin', color=self.BORDER_COLOR),
            right=Side(style='thin', color=self.BORDER_COLOR),
            top=Side(style='thin', color=self.BORDER_COLOR),
            bottom=Side(style='thin', color=self.BORDER_COLOR)
        )
        self.card_border = Border(
            left=Side(style='medium', color=self.BLUE_ACCENT),
            right=Side(style='thin', color=self.BORDER_COLOR),
            top=Side(style='thin', color=self.BORDER_COLOR),
            bottom=Side(style='thin', color=self.BORDER_COLOR)
        )

    def _auto_fit_columns(self, ws, max_len_cap=35):
        for col in ws.columns:
            max_len = 0
            col_letter = get_column_letter(col[0].column)
            for cell in col:
                val_str = str(cell.value or '')
                if cell.number_format and ('$' in cell.number_format or '%' in cell.number_format):
                    max_len = max(max_len, len(val_str) + 6)
                else:
                    max_len = max(max_len, len(val_str))
            ws.column_dimensions[col_letter].width = min(max(max_len + 3, 12), max_len_cap)

    def build_executive_summary(self, summary_info, insights_text):
        ws = self.wb.create_sheet(title="Executive Summary")
        ws.views.sheetView[0].showGridLines = True

        # Header Banner
        ws.merge_cells("A1:G1")
        ws["A1"] = "EXECUTIVE SALES FORECAST & VARIANCE DASHBOARD"
        ws["A1"].font = self.font_title
        ws["A1"].fill = self.fill_title
        ws["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
        ws.row_dimensions[1].height = 35

        ws.merge_cells("A2:G2")
        ws["A2"] = "Q4 2017 Model Evaluation, Variance Flagging & Strategic Recommendations"
        ws["A2"].font = self.font_subtitle
        ws["A2"].fill = self.fill_title
        ws["A2"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
        ws.row_dimensions[2].height = 20

        # KPI Cards (Row 4 - 6)
        cards = [
            ("PRIMARY MODEL", summary_info['best_method'], "A", "B"),
            ("PRIMARY MODEL MAPE", f"{summary_info['primary_mape']*100:.1f}%", "C", "D"),
            ("FLAGGED OUTLIERS (>10%)", f"{summary_info['flagged_count']} / 3 Months", "E", "F"),
            ("Q4 ACTUAL VS FORECAST", f"${summary_info['q4_actual']:,.0f} vs ${summary_info['q4_forecast']:,.0f}", "G", "G")
        ]

        for title, val, start_col, end_col in cards:
            c_top = f"{start_col}4"
            c_bot = f"{start_col}5"
            if start_col != end_col:
                ws.merge_cells(f"{start_col}4:{end_col}4")
                ws.merge_cells(f"{start_col}5:{end_col}5")

            ws[c_top] = title
            ws[c_top].font = self.font_card_lbl
            ws[c_top].fill = self.fill_card
            ws[c_top].alignment = Alignment(horizontal="center", vertical="center")

            ws[c_bot] = val
            ws[c_bot].font = self.font_card_num
            ws[c_bot].fill = self.fill_card
            ws[c_bot].alignment = Alignment(horizontal="center", vertical="center")

            for r in [4, 5]:
                for col_name in [start_col, end_col]:
                    cell = ws[f"{col_name}{r}"]
                    cell.border = self.card_border

        ws.row_dimensions[4].height = 18
        ws.row_dimensions[5].height = 30

        # Executive Insights Block (Row 8 onwards)
        ws.merge_cells("A8:G8")
        ws["A8"] = "EXECUTIVE TAKEAWAYS & ACTIONABLE RECOMMENDATIONS"
        ws["A8"].font = self.font_header
        ws["A8"].fill = self.fill_header
        ws["A8"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
        ws.row_dimensions[8].height = 25

        row_idx = 9
        for line in insights_text:
            ws.merge_cells(f"A{row_idx}:G{row_idx}")
            ws[f"A{row_idx}"] = line
            ws[f"A{row_idx}"].font = self.font_regular
            ws[f"A{row_idx}"].alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
            ws.row_dimensions[row_idx].height = 24
            for col in ["A","B","C","D","E","F","G"]:
                ws[f"{col}{row_idx}"].border = self.thin_border
            row_idx += 1

        self._auto_fit_columns(ws)

    def build_forecast_vs_actual(self, historical_df, holdout_df, res_overall):
        ws = self.wb.create_sheet(title="Forecast vs Actual")
        ws.views.sheetView[0].showGridLines = True

        headers = ["Month", "Actual Net Revenue ($)", "Moving Avg Forecast ($)", "Linear Trend Forecast ($)", "Primary Forecast ($)", "Dollar Variance ($)", "Variance %"]
        
        ws.append([]) # Row 1 blank
        ws.append(headers) # Row 2
        
        for col_num, h in enumerate(headers, 1):
            cell = ws.cell(row=2, column=col_num)
            cell.font = self.font_header
            cell.fill = self.fill_header
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = self.thin_border
        ws.row_dimensions[2].height = 25

        # Populate historical data
        row_idx = 3
        for _, r in historical_df.iterrows():
            ws.append([
                r['year_month'],
                r['net_revenue'],
                None,
                None,
                None,
                None,
                None
            ])
            ws.cell(row=row_idx, column=2).number_format = '$#,##0.00'
            for c in range(1, 8):
                ws.cell(row=row_idx, column=c).border = self.thin_border
                ws.cell(row=row_idx, column=c).font = self.font_regular
            row_idx += 1

        # Populate holdout forecast data
        test_start_row = row_idx
        for _, r in res_overall.iterrows():
            act = r['actual']
            ma = r['ma_forecast']
            lt = r['lt_forecast']
            pri = r['primary_forecast']
            d_var = act - pri
            p_var = d_var / pri if pri != 0 else 0

            ws.append([
                r['year_month'],
                act,
                ma,
                lt,
                pri,
                d_var,
                p_var
            ])

            ws.cell(row=row_idx, column=2).number_format = '$#,##0.00'
            ws.cell(row=row_idx, column=3).number_format = '$#,##0.00'
            ws.cell(row=row_idx, column=4).number_format = '$#,##0.00'
            ws.cell(row=row_idx, column=5).number_format = '$#,##0.00'
            ws.cell(row=row_idx, column=6).number_format = '$#,##0.00'
            ws.cell(row=row_idx, column=7).number_format = '0.0%'

            for c in range(1, 8):
                cell = ws.cell(row=row_idx, column=c)
                cell.border = self.thin_border
                cell.font = self.font_bold

            row_idx += 1

        # Add Line Chart
        chart = LineChart()
        chart.title = "Monthly Net Revenue: Actual vs MA & Linear Trend Forecasts"
        chart.style = 13
        chart.y_axis.title = "Net Revenue ($)"
        chart.x_axis.title = "Year-Month"
        chart.width = 18
        chart.height = 12

        data = Reference(ws, min_col=2, min_row=2, max_col=4, max_row=row_idx-1)
        cats = Reference(ws, min_col=1, min_row=3, max_row=row_idx-1)
        chart.add_data(data, titles_from_data=True)
        chart.set_categories(cats)

        ws.add_chart(chart, "I2")
        self._auto_fit_columns(ws)

    def build_variance_report(self, var_overall, var_region, var_category):
        ws = self.wb.create_sheet(title="Variance Report")
        ws.views.sheetView[0].showGridLines = True

        headers = ["Segment / Scope", "Dimension Name", "Month", "Actual ($)", "Primary Forecast ($)", "Dollar Variance ($)", "Variance %", "Status Flag"]

        ws.append([]) # Row 1 blank
        ws.append(headers) # Row 2

        for col_num, h in enumerate(headers, 1):
            cell = ws.cell(row=2, column=col_num)
            cell.font = self.font_header
            cell.fill = self.fill_header
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = self.thin_border
        ws.row_dimensions[2].height = 25

        row_idx = 3

        def append_rows(df, scope_lbl, dim_col=None):
            nonlocal row_idx
            for _, r in df.iterrows():
                dim_val = r[dim_col] if dim_col and dim_col in r else "Overall Business"
                act = r['actual']
                fc = r['primary_forecast']
                d_var = r['dollar_variance']
                p_var = r['variance_pct']
                flag = r['status_flag']

                ws.append([
                    scope_lbl,
                    dim_val,
                    r['year_month'],
                    act,
                    fc,
                    d_var,
                    p_var,
                    flag
                ])

                ws.cell(row=row_idx, column=4).number_format = '$#,##0.00'
                ws.cell(row=row_idx, column=5).number_format = '$#,##0.00'
                ws.cell(row=row_idx, column=6).number_format = '$#,##0.00'
                ws.cell(row=row_idx, column=7).number_format = '0.0%'

                for c in range(1, 9):
                    cell = ws.cell(row=row_idx, column=c)
                    cell.border = self.thin_border
                    cell.font = self.font_regular
                    if c == 8:
                        cell.alignment = Alignment(horizontal="center")

                row_idx += 1

        append_rows(var_overall, "Overall")
        append_rows(var_region, "Regional", "region_name")
        append_rows(var_category, "Category", "category")

        red_fill = PatternFill(start_color=self.RED_BG, end_color=self.RED_BG, fill_type="solid")
        red_font = Font(name="Calibri", size=11, bold=True, color=self.RED_TEXT)
        green_fill = PatternFill(start_color=self.GREEN_BG, end_color=self.GREEN_BG, fill_type="solid")
        green_font = Font(name="Calibri", size=11, bold=True, color=self.GREEN_TEXT)

        ws.conditional_formatting.add(
            f"H3:H{row_idx-1}",
            CellIsRule(operator='equal', formula=['"Investigate"'], stopIfTrue=True, fill=red_fill, font=red_font)
        )
        ws.conditional_formatting.add(
            f"H3:H{row_idx-1}",
            CellIsRule(operator='equal', formula=['"On Track"'], stopIfTrue=True, fill=green_fill, font=green_font)
        )

        self._auto_fit_columns(ws)

    def build_breakdown(self, var_region, var_category):
        ws = self.wb.create_sheet(title="Regional & Category Breakdown")
        ws.views.sheetView[0].showGridLines = True

        # Region Table
        ws.merge_cells("A1:G1")
        ws["A1"] = "REGIONAL VARIANCE BREAKDOWN (Q4 HOUDOUT)"
        ws["A1"].font = self.font_header
        ws["A1"].fill = self.fill_header
        ws["A1"].alignment = Alignment(horizontal="left", indent=1)
        ws.row_dimensions[1].height = 24

        headers = ["Region", "Month", "Actual ($)", "Forecast ($)", "Dollar Variance ($)", "Variance %", "Flag"]
        ws.append(headers) # Row 2
        for col_num, h in enumerate(headers, 1):
            cell = ws.cell(row=2, column=col_num)
            cell.font = self.font_sub_header
            cell.fill = self.fill_sub_header
            cell.alignment = Alignment(horizontal="center")
            cell.border = self.thin_border

        row_idx = 3
        for _, r in var_region.iterrows():
            ws.append([
                r['region_name'],
                r['year_month'],
                r['actual'],
                r['primary_forecast'],
                r['dollar_variance'],
                r['variance_pct'],
                r['status_flag']
            ])
            ws.cell(row=row_idx, column=3).number_format = '$#,##0.00'
            ws.cell(row=row_idx, column=4).number_format = '$#,##0.00'
            ws.cell(row=row_idx, column=5).number_format = '$#,##0.00'
            ws.cell(row=row_idx, column=6).number_format = '0.0%'
            for c in range(1, 8):
                ws.cell(row=row_idx, column=c).border = self.thin_border
                ws.cell(row=row_idx, column=c).font = self.font_regular
            row_idx += 1

        reg_end_row = row_idx - 1

        # Category Table
        row_idx += 2
        cat_start_hdr = row_idx
        ws.merge_cells(f"A{row_idx}:G{row_idx}")
        ws[f"A{row_idx}"] = "CATEGORY VARIANCE BREAKDOWN (Q4 HOUDOUT)"
        ws[f"A{row_idx}"].font = self.font_header
        ws[f"A{row_idx}"].fill = self.fill_header
        ws[f"A{row_idx}"].alignment = Alignment(horizontal="left", indent=1)
        ws.row_dimensions[row_idx].height = 24

        row_idx += 1
        cat_hdr_row = row_idx
        ws.append(headers)
        for col_num, h in enumerate(headers, 1):
            cell = ws.cell(row=cat_hdr_row, column=col_num)
            cell.font = self.font_sub_header
            cell.fill = self.fill_sub_header
            cell.alignment = Alignment(horizontal="center")
            cell.border = self.thin_border

        row_idx += 1
        cat_data_start = row_idx
        for _, r in var_category.iterrows():
            ws.append([
                r['category'],
                r['year_month'],
                r['actual'],
                r['primary_forecast'],
                r['dollar_variance'],
                r['variance_pct'],
                r['status_flag']
            ])
            ws.cell(row=row_idx, column=3).number_format = '$#,##0.00'
            ws.cell(row=row_idx, column=4).number_format = '$#,##0.00'
            ws.cell(row=row_idx, column=5).number_format = '$#,##0.00'
            ws.cell(row=row_idx, column=6).number_format = '0.0%'
            for c in range(1, 8):
                ws.cell(row=row_idx, column=c).border = self.thin_border
                ws.cell(row=row_idx, column=c).font = self.font_regular
            row_idx += 1

        cat_end_row = row_idx - 1

        # Add Bar Chart for Regional Actual vs Forecast
        chart_reg = BarChart()
        chart_reg.type = "col"
        chart_reg.style = 10
        chart_reg.title = "Regional Sales: Actual vs Forecast (Q4)"
        chart_reg.y_axis.title = "Net Revenue ($)"
        chart_reg.width = 16
        chart_reg.height = 10

        data_reg = Reference(ws, min_col=3, min_row=2, max_col=4, max_row=reg_end_row)
        cats_reg = Reference(ws, min_col=1, min_row=3, max_row=reg_end_row)
        chart_reg.add_data(data_reg, titles_from_data=True)
        chart_reg.set_categories(cats_reg)
        ws.add_chart(chart_reg, "I2")

        # Add Bar Chart for Category Actual vs Forecast
        chart_cat = BarChart()
        chart_cat.type = "col"
        chart_cat.style = 11
        chart_cat.title = "Category Sales: Actual vs Forecast (Q4)"
        chart_cat.y_axis.title = "Net Revenue ($)"
        chart_cat.width = 16
        chart_cat.height = 10

        data_cat = Reference(ws, min_col=3, min_row=cat_hdr_row, max_col=4, max_row=cat_end_row)
        cats_cat = Reference(ws, min_col=1, min_row=cat_data_start, max_row=cat_end_row)
        chart_cat.add_data(data_cat, titles_from_data=True)
        chart_cat.set_categories(cats_cat)
        ws.add_chart(chart_cat, f"I{cat_hdr_row}")

        self._auto_fit_columns(ws)

    def save(self):
        self.wb.save(self.output_path)
        print(f"Dashboard saved successfully to {self.output_path}")

def build_full_dashboard(output_file, summary_info, insights_text, historical_df, holdout_df, res_overall, var_overall, var_region, var_category):
    builder = ForecastDashboardBuilder(output_file)
    builder.build_executive_summary(summary_info, insights_text)
    builder.build_forecast_vs_actual(historical_df, holdout_df, res_overall)
    builder.build_variance_report(var_overall, var_region, var_category)
    builder.build_breakdown(var_region, var_category)
    builder.save()

if __name__ == '__main__':
    print("Dashboard module ready.")
