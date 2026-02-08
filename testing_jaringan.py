import re
import pandas as pd
from bokeh.plotting import figure, show
from bokeh.models import HoverTool, DatetimeTicker
from bokeh.io import output_file
from datetime import datetime

def parse_iperf_file(filepath):
    with open(filepath, "r") as f:
        text = f.read()

    # pisahkan per blok run iperf
    blocks = text.split("========================================")

    records = []

    for block in blocks:
        # --- ambil timestamp ---
        ts_match = re.search(r"Timestamp:\s*(.*)", block)
        if not ts_match:
            continue

        timestamp = datetime.strptime(
            ts_match.group(1).strip(),
            "%Y-%m-%d %H:%M:%S"
        )

        # --- ambil baris sender ---
        sender_match = re.search(
            r"([\d\.]+)\s*(Kbits|Mbits)/sec.*sender",
            block
        )
        if not sender_match:
            continue

        value = float(sender_match.group(1))
        unit = sender_match.group(2)

        # konversi ke Mbps
        speed_mbps = value / 1000 if unit == "Kbits" else value

        records.append({
            "datetime": timestamp,
            "speed_mbps": speed_mbps
        })

    return pd.DataFrame(records)


df = parse_iperf_file("soal_chart_bokeh.txt")

df["speed_mbps"] = df["speed_mbps"].replace(0, None)

print(df.head())

output_file("network_speed.html")

p = figure(
    title="Network Speed Monitoring (iperf)",
    x_axis_type="datetime",
    x_axis_label="Date Time",
    y_axis_label="Speed (Mbps)",
    width=1000,
    height=300,
    tools="pan,wheel_zoom,box_zoom,reset"
)

# X-axis per jam
p.xaxis.ticker = DatetimeTicker(desired_num_ticks=24)
p.xaxis.formatter.hours = "%H:%M"
p.xaxis.major_label_orientation = 0.785

p.line(df["datetime"], df["speed_mbps"], line_width=2)
p.circle(df["datetime"], df["speed_mbps"], size=7)


hover = HoverTool(
    tooltips=[
        ("Waktu", "@x{%Y-%m-%d %H:%M}"),
        ("Speed", "@y Mbps")
    ],
    formatters={
        "@x": "datetime"
    }
)

p.add_tools(hover)

show(p)
