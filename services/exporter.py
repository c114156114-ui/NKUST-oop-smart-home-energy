import csv
from pathlib import Path
from html import escape


class CsvExporter:
    """CSV 匯出器。"""

    def export(self, records, output_path):
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        fieldnames = [
            "id",
            "date",
            "room",
            "appliance",
            "watt",
            "hours",
            "is_standby",
            "kwh"
        ]

        with open(output_path, "w", newline="", encoding="utf-8-sig") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()

            for record in records:
                writer.writerow({
                    "id": record["id"],
                    "date": record["date"],
                    "room": record["room"],
                    "appliance": record["appliance"],
                    "watt": record["watt"],
                    "hours": record["hours"],
                    "is_standby": record["is_standby"],
                    "kwh": record["kwh"]
                })

        return output_path


class HtmlExporter:
    """HTML 月報匯出器。"""

    def export(self, records, output_path, month=None):
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        # 如果有指定月份，只保留該月份的紀錄
        if month:
            records = [
                record for record in records
                if record["date"].startswith(month)
            ]

        total_kwh = sum(record["kwh"] for record in records)
        total_count = len(records)

        # 建立 HTML 表格內容
        table_rows = ""

        for record in records:
            standby_text = "是" if record["is_standby"] else "否"

            table_rows += f"""
            <tr>
                <td>{escape(str(record["id"]))}</td>
                <td>{escape(str(record["date"]))}</td>
                <td>{escape(str(record["room"]))}</td>
                <td>{escape(str(record["appliance"]))}</td>
                <td>{escape(str(record["watt"]))}</td>
                <td>{escape(str(record["hours"]))}</td>
                <td>{standby_text}</td>
                <td>{escape(str(record["kwh"]))}</td>
            </tr>
            """

        month_title = escape(month) if month else "全部月份"

        html_content = f"""
        <!DOCTYPE html>
        <html lang="zh-TW">
        <head>
            <meta charset="UTF-8">
            <title>家庭用電月報</title>
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    margin: 40px;
                    background-color: #f5f7fa;
                }}

                h1, h2 {{
                    color: #26364a;
                }}

                .summary {{
                    background: white;
                    padding: 20px;
                    margin-bottom: 25px;
                    border-radius: 10px;
                }}

                table {{
                    width: 100%;
                    border-collapse: collapse;
                    background: white;
                }}

                th, td {{
                    padding: 12px;
                    border: 1px solid #ddd;
                    text-align: center;
                }}

                th {{
                    background-color: #dce8f2;
                }}

                tr:nth-child(even) {{
                    background-color: #f2f6fa;
                }}
            </style>
        </head>

        <body>
            <h1>智慧家庭用電管理系統</h1>
            <h2>{month_title} 用電報表</h2>

            <div class="summary">
                <h3>用電統計</h3>
                <p>紀錄筆數：{total_count} 筆</p>
                <p>總用電量：{total_kwh:.3f} kWh</p>
            </div>

            <h3>用電明細</h3>

            <table>
                <tr>
                    <th>ID</th>
                    <th>日期</th>
                    <th>房間</th>
                    <th>家電</th>
                    <th>功率 (W)</th>
                    <th>使用時數</th>
                    <th>待機狀態</th>
                    <th>用電量 (kWh)</th>
                </tr>

                {table_rows}
            </table>
        </body>
        </html>
        """

        with open(output_path, "w", encoding="utf-8") as file:
            file.write(html_content)

        return output_path


class ExporterFactory:
    """匯出器工廠，依格式建立不同的匯出器。"""

    @staticmethod
    def create_exporter(export_format):
        export_format = export_format.lower()

        if export_format == "csv":
            return CsvExporter()

        elif export_format == "html":
            return HtmlExporter()

        else:
            raise ValueError(
                "不支援的匯出格式，請選擇 csv 或 html"
            )
