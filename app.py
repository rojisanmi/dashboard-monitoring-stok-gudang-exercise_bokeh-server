"""
Studi Kasus 3 - Aplikasi Bokeh Server: Monitoring Stok Gudang
Mata kuliah : Visualisasi Data (CAK4XBB3)

AUTHOR:
    Roji Ihsan Azmi          

Jalankan dengan:
    bokeh serve --show app.py

Fitur:
1. Select gudang + MultiSelect produk
2. DateRangeSlider untuk memilih periode
3. Line chart stok harian per produk + bar chart stok rata-rata
4. Garis batas stok minimum (Span); produk di bawah batas diberi label "Perlu restock"
"""

import numpy as np
import pandas as pd

from bokeh.core.properties import field
from bokeh.io import curdoc
from bokeh.layouts import column, row
from bokeh.models import (
    BoxAnnotation, Button, ColumnDataSource, DateRangeSlider,
    DatetimeTickFormatter, Div, FactorRange, GlobalInlineStyleSheet,
    HoverTool, InlineStyleSheet, Label, LabelSet, Legend, LegendItem,
    MultiSelect, Range1d, Select, Slider, Span,
)
from bokeh.plotting import figure

# ----------------------------------------------------------------------
# 0. KONFIGURASI: author, warna, dan konstanta
# ----------------------------------------------------------------------
AUTHOR = [
    ("Roji Ihsan Azmi")
]

NAVY, INDIGO = "#1F2A44", "#4F46E5"
DANGER, SUCCESS = "#E5484D", "#12A150"
MUTED, GRID, CARD_BORDER = "#64748B", "#E8ECF4", "#E6EAF2"
FONT = "Inter, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
CARD_STYLE = {
    "background": "#FFFFFF", "border-radius": "14px", "border": f"1px solid {CARD_BORDER}",
    "box-shadow": "0 1px 3px rgba(16,24,40,.07)", "overflow": "hidden",
}

# Pembungkus internal Div (.bk-clearfix) secara default selebar isinya; paksa selebar Div-nya
FULL_WIDTH = InlineStyleSheet(css=".bk-clearfix { display:block; width:100%; box-sizing:border-box; }")

GUDANG = ["Gudang Jakarta", "Gudang Bandung", "Gudang Surabaya"]
PRODUK = [
    "Beras 5kg", "Minyak Goreng 2L", "Gula 1kg", "Tepung Terigu 1kg",
    "Kopi Bubuk 200g", "Teh Celup 25s", "Susu UHT 1L", "Mie Instan",
    "Sabun Mandi", "Deterjen 800g",
]
# Warna produk sengaja tanpa merah, karena merah dipakai khusus untuk peringatan restock
PALETTE = ["#4F46E5", "#0EA5E9", "#10B981", "#F59E0B", "#8B5CF6",
           "#14B8A6", "#F97316", "#64748B", "#EC4899", "#84CC16"]
COLORS = dict(zip(PRODUK, PALETTE))

DEFAULT_PRODUK = PRODUK[:5]
DEFAULT_MIN_STOCK = 155


# ----------------------------------------------------------------------
# 1. LOAD & PREPARE DATA (data sintetik: 3 gudang x 10 produk x 6 bulan)
# ----------------------------------------------------------------------
def generate_data(seed: int = 42) -> pd.DataFrame:
    """Buat data stok harian: stok turun karena penjualan, lalu naik saat restock."""
    rng = np.random.default_rng(seed)
    dates = pd.date_range("2026-06-01", "2026-11-30", freq="D")  # 6 bulan
    rows = []
    for g in GUDANG:
        for p in PRODUK:
            capacity = rng.integers(300, 600)        # stok maksimum
            reorder_at = rng.integers(40, 160)       # titik gudang melakukan restock
            avg_sales = rng.integers(8, 25)          # rata-rata penjualan/hari
            stock = capacity * rng.uniform(0.5, 1.0)
            for d in dates:
                stock -= max(0, rng.normal(avg_sales, avg_sales * 0.4))
                if stock <= reorder_at and rng.random() < 0.12:  # restock acak
                    stock += rng.uniform(0.6, 0.9) * capacity
                stock = float(np.clip(stock, 0, capacity))
                rows.append((d, g, p, round(stock)))
    return pd.DataFrame(rows, columns=["tanggal", "gudang", "produk", "stok"])


df = generate_data()
DATE_MIN, DATE_MAX = df["tanggal"].min(), df["tanggal"].max()

# ----------------------------------------------------------------------
# 2. WIDGETS
# ----------------------------------------------------------------------
select_gudang = Select(title="Gudang", value=GUDANG[0], options=GUDANG,
                       sizing_mode="stretch_width")
multi_produk = MultiSelect(
    title="Produk  (Ctrl/Cmd + klik untuk memilih banyak)",
    value=DEFAULT_PRODUK, options=PRODUK, height=230, sizing_mode="stretch_width",
)
date_slider = DateRangeSlider(
    title="Periode", start=DATE_MIN, end=DATE_MAX, value=(DATE_MIN, DATE_MAX),
    step=1, format="%d %b %Y", bar_color=INDIGO, sizing_mode="stretch_width",
)
min_slider = Slider(
    title="Batas stok minimum (unit)", start=0, end=300, step=5,
    value=DEFAULT_MIN_STOCK, bar_color=DANGER, sizing_mode="stretch_width",
)
btn_reset = Button(label="Reset filter", button_type="primary", sizing_mode="stretch_width")

alert_box = Div(text="", sizing_mode="stretch_width", stylesheets=[FULL_WIDTH])

# ----------------------------------------------------------------------
# 3. HEADER, KPI, FOOTER (Div berisi HTML)
# ----------------------------------------------------------------------
chips = "".join(
    f"<span style=\"background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.28);"
    f"border-radius:999px;padding:6px 14px;font-size:13px;white-space:nowrap\">{n}"
    f"<b style=\"opacity:.85;margin-left:8px;font-weight:600\">{nim}</b></span>"
    for n in AUTHOR
)
header = Div(
    sizing_mode="stretch_width", stylesheets=[FULL_WIDTH],
    text=f"""
    <div style="font-family:{FONT};background:linear-gradient(120deg,{NAVY} 0%,#3B3FD8 100%);
                color:#fff;border-radius:16px;padding:22px 28px;
                box-shadow:0 4px 14px rgba(31,42,68,.25)">
      <div style="font-size:12px;letter-spacing:1.6px;text-transform:uppercase;opacity:.75">
        Studi Kasus 3 &middot; Visualisasi Data (CAK4XBB3) &middot; Bokeh Server</div>
      <div style="font-size:28px;font-weight:700;margin:6px 0 2px">&#128230; Monitoring Stok Gudang</div>
      <div style="opacity:.85;font-size:14px">3 gudang &middot; 10 produk &middot;
        data stok harian 6 bulan ({DATE_MIN:%d %b %Y} &ndash; {DATE_MAX:%d %b %Y})</div>
      <div style="margin-top:16px;display:flex;flex-wrap:wrap;gap:8px">{chips}</div>
    </div>""",
)

kpi = Div(text="", sizing_mode="stretch_width", stylesheets=[FULL_WIDTH])

footer = Div(
    sizing_mode="stretch_width", stylesheets=[FULL_WIDTH],
    text=f"<div style=\"font-family:{FONT};text-align:center;color:{MUTED};font-size:12px;padding:6px 0 14px\">"
         "Dibangun dengan Python &middot; Bokeh Server &middot; pandas &nbsp;|&nbsp; "
         "Jalankan: <code>bokeh serve --show app.py</code></div>",
)


def kpi_card(label, value, sub, accent):
    return (
        f"<div style=\"flex:1;min-width:170px;background:#fff;border:1px solid {CARD_BORDER};"
        f"border-left:5px solid {accent};border-radius:12px;padding:14px 16px;"
        f"box-shadow:0 1px 3px rgba(16,24,40,.07)\">"
        f"<div style=\"font-size:12px;color:{MUTED};text-transform:uppercase;letter-spacing:.8px\">{label}</div>"
        f"<div style=\"font-size:26px;font-weight:700;color:{NAVY};margin:2px 0\">{value}</div>"
        f"<div style=\"font-size:12px;color:{MUTED}\">{sub}</div></div>"
    )


def section_title(text):
    return Div(
        text=f"<div style=\"font-family:{FONT};font-weight:700;color:{NAVY};font-size:15px\">{text}</div>",
        sizing_mode="stretch_width", stylesheets=[FULL_WIDTH],
    )


# ----------------------------------------------------------------------
# 4. DATA SOURCE & PLOTS
# ----------------------------------------------------------------------
# Satu ColumnDataSource per produk (glyph line tidak mendukung filter CDSView)
prod_sources = {
    p: ColumnDataSource(data=dict(tanggal=[], produk=[], stok=[], warna=[])) for p in PRODUK
}
bar_source = ColumnDataSource(
    data=dict(produk=[], rata2=[], warna=[], status=[], label=[], label_y=[], nilai=[])
)


def style_figure(p):
    p.background_fill_color = "#FFFFFF"
    p.border_fill_color = "#FFFFFF"
    p.outline_line_color = None
    p.grid.grid_line_color = GRID
    p.xgrid.grid_line_color = None
    p.axis.axis_line_color = "#CBD5E1"
    p.axis.major_tick_line_color = "#CBD5E1"
    p.axis.minor_tick_line_color = None
    p.axis.major_label_text_color = MUTED
    p.axis.axis_label_text_color = MUTED
    p.axis.axis_label_text_font_style = "normal"
    p.title.text_font_size = "14pt"
    p.title.text_color = NAVY
    p.title.align = "left"
    p.toolbar.logo = None
    p.toolbar.autohide = True
    p.min_border_left = 20
    p.min_border_right = 20
    p.styles = CARD_STYLE


# --- Line chart: stok harian per produk -------------------------------
p_line = figure(
    title="Stok Harian per Produk", x_axis_type="datetime", y_axis_label="Stok (unit)",
    x_range=Range1d(DATE_MIN, DATE_MAX), y_range=Range1d(0, 600),
    height=400, sizing_mode="stretch_width",
    tools="pan,wheel_zoom,box_zoom,reset,save",
)
style_figure(p_line)
p_line.xaxis.formatter = DatetimeTickFormatter(days="%d %b", months="%b %Y")

# Zona bahaya (di bawah batas minimum) + garis batas (Span) + label teks
danger_line = BoxAnnotation(bottom=0, top=DEFAULT_MIN_STOCK, fill_color=DANGER,
                            fill_alpha=0.07, line_color=None, level="underlay")
span_line = Span(location=DEFAULT_MIN_STOCK, dimension="width",
                 line_color=DANGER, line_dash="dashed", line_width=2)
label_line = Label(x=10, x_units="screen", y=DEFAULT_MIN_STOCK, y_units="data",
                   text="", text_color=DANGER, text_font_size="9pt", text_font_style="bold",
                   text_baseline="bottom", y_offset=3,
                   background_fill_color="#FFFFFF", background_fill_alpha=0.8)
for a in (danger_line, span_line, label_line):
    p_line.add_layout(a)

# Satu garis + satu titik-hover per produk, sehingga legend bisa di-klik untuk menyembunyikan produk.
line_renderers, dot_renderers = {}, {}
for prod in PRODUK:
    src = prod_sources[prod]
    line_renderers[prod] = p_line.line(
        x="tanggal", y="stok", source=src, line_color=COLORS[prod], line_width=2.2,
    )
    dot_renderers[prod] = p_line.scatter(
        x="tanggal", y="stok", source=src, size=9,
        fill_alpha=0, line_alpha=0,                       # tidak terlihat sampai di-hover
        hover_fill_color=COLORS[prod], hover_fill_alpha=1,
        hover_line_color="#FFFFFF", hover_line_alpha=1,
    )

p_line.add_tools(HoverTool(
    renderers=list(dot_renderers.values()), mode="mouse", point_policy="snap_to_data",
    tooltips=(
        f"<div style='font-family:{FONT};padding:2px 4px'>"
        "<div style='font-weight:700;color:@warna'>@produk</div>"
        "<div>Tanggal: <b>@tanggal{%d %b %Y}</b></div>"
        "<div>Stok: <b>@stok{0}</b> unit</div></div>"
    ),
    formatters={"@tanggal": "datetime"},
))

legend = Legend(items=[], orientation="horizontal", location="center",
                click_policy="hide", label_text_font_size="9pt",
                label_text_color=NAVY, border_line_color=None,
                background_fill_alpha=0, spacing=12, padding=4)
p_line.add_layout(legend, "above")

# --- Bar chart: stok rata-rata ----------------------------------------
p_bar = figure(
    title="Stok Rata-rata pada Periode Terpilih", x_range=FactorRange(),
    y_range=Range1d(0, 600), y_axis_label="Rata-rata stok (unit)",
    height=360, sizing_mode="stretch_width", tools="pan,reset,save",
    toolbar_location="above",
)
style_figure(p_bar)
p_bar.xaxis.major_label_text_font_size = "9pt"
p_bar.xaxis.major_label_orientation = 0.5

danger_bar = BoxAnnotation(bottom=0, top=DEFAULT_MIN_STOCK, fill_color=DANGER,
                           fill_alpha=0.07, line_color=None, level="underlay")
span_bar = Span(location=DEFAULT_MIN_STOCK, dimension="width",
                line_color=DANGER, line_dash="dashed", line_width=2)
for a in (danger_bar, span_bar):
    p_bar.add_layout(a)

p_bar.vbar(x="produk", top="rata2", width=0.68, source=bar_source,
           fill_color=field("warna"), line_color=field("warna"), fill_alpha=0.92)
p_bar.add_layout(LabelSet(                       # nilai rata-rata di dasar bar
    x="produk", y=0, text="nilai", source=bar_source, text_align="center",
    text_baseline="bottom", y_offset=8, text_color="#FFFFFF",
    text_font_size="9pt", text_font_style="bold",
))
p_bar.add_layout(LabelSet(                       # label peringatan di atas bar
    x="produk", y="label_y", text="label", source=bar_source, text_align="center",
    text_baseline="bottom", y_offset=6, text_color=DANGER,
    text_font_size="10pt", text_font_style="bold",
))
p_bar.add_tools(HoverTool(
    tooltips=(
        f"<div style='font-family:{FONT};padding:2px 4px'>"
        "<div style='font-weight:700'>@produk</div>"
        "<div>Rata-rata stok: <b>@rata2{0.0}</b> unit</div>"
        "<div>Status: <b>@status</b></div></div>"
    ),
))


# ----------------------------------------------------------------------
# 5. REFRESH: update semua plot saat widget berubah
# ----------------------------------------------------------------------
def refresh():
    # value_as_datetime bertipe timezone-aware (UTC) -> buang tz agar cocok dengan kolom tanggal
    start, end = (pd.Timestamp(d).tz_localize(None) for d in date_slider.value_as_datetime)
    min_stock = min_slider.value
    produk_dipilih = [p for p in PRODUK if p in multi_produk.value]  # jaga urutan

    # Filter data: gudang + produk + periode
    mask = (
        (df["gudang"] == select_gudang.value)
        & (df["produk"].isin(produk_dipilih))
        & (df["tanggal"] >= start)
        & (df["tanggal"] <= end)
    )
    sub = df[mask]

    # --- line chart
    for p in PRODUK:
        d = sub[sub["produk"] == p]
        prod_sources[p].data = dict(
            tanggal=d["tanggal"].values, produk=d["produk"].tolist(),
            stok=d["stok"].tolist(), warna=[COLORS[p]] * len(d),
        )
        line_renderers[p].visible = True       # reset status hide dari klik legend
        dot_renderers[p].visible = True
    ada_data = [p for p in produk_dipilih if (sub["produk"] == p).any()]
    legend.items = [
        LegendItem(label=p, renderers=[line_renderers[p], dot_renderers[p]]) for p in ada_data
    ]
    y_top = max(float(sub["stok"].max()) if len(sub) else 0, float(min_stock), 50) * 1.12
    p_line.x_range.start = p_line.x_range.reset_start = start
    p_line.x_range.end = p_line.x_range.reset_end = end
    p_line.y_range.start = p_line.y_range.reset_start = 0
    p_line.y_range.end = p_line.y_range.reset_end = y_top

    # --- bar chart: rata-rata stok per produk
    avg = sub.groupby("produk")["stok"].mean().reindex(produk_dipilih).dropna()
    produk_bar = list(avg.index)
    rata2 = avg.values.tolist()
    perlu = [v < min_stock for v in rata2]

    p_bar.x_range.factors = produk_bar
    bar_source.data = dict(
        produk=produk_bar,
        rata2=rata2,
        warna=[DANGER if x else COLORS[p] for p, x in zip(produk_bar, perlu)],
        status=["Perlu restock" if x else "Aman" for x in perlu],
        label=["Perlu restock" if x else "" for x in perlu],
        label_y=[max(v, min_stock) for v in rata2],   # di atas bar dan di atas garis batas
        nilai=[f"{v:.0f}" for v in rata2],
    )
    bar_top = max(rata2 + [float(min_stock), 50]) * 1.3
    p_bar.y_range.start = p_bar.y_range.reset_start = 0
    p_bar.y_range.end = p_bar.y_range.reset_end = bar_top

    # --- Span / zona bahaya / label batas minimum di kedua chart
    for sp, box in ((span_line, danger_line), (span_bar, danger_bar)):
        sp.location = min_stock
        box.top = min_stock
    label_line.y = min_stock
    label_line.text = f"Batas minimum: {min_stock} unit"

    # --- judul chart
    p_line.title.text = f"Stok Harian per Produk  -  {select_gudang.value}"
    p_bar.title.text = (f"Stok Rata-rata  ({start:%d %b %Y} - {end:%d %b %Y})   "
                        f"|   garis merah = batas minimum {min_stock} unit")

    # --- KPI cards
    n_prod, n_restock = len(produk_bar), sum(perlu)
    if n_prod:
        idx = sub["stok"].idxmin()
        low = sub.loc[idx]
        kpi_vals = [
            kpi_card("Gudang", select_gudang.value.replace("Gudang ", ""),
                     f"{n_prod} produk dipilih", INDIGO),
            kpi_card("Rata-rata stok", f"{np.mean(rata2):.0f} <span style='font-size:14px'>unit</span>",
                     f"{(end - start).days + 1} hari periode", "#0EA5E9"),
            kpi_card("Perlu restock", f"{n_restock} <span style='font-size:14px'>dari {n_prod} produk</span>",
                     "rata-rata di bawah batas minimum" if n_restock else "semua produk aman",
                     DANGER if n_restock else SUCCESS),
            kpi_card("Stok harian terendah", f"{int(low['stok'])} <span style='font-size:14px'>unit</span>",
                     f"{low['produk']} &middot; {low['tanggal']:%d %b %Y}", "#F59E0B"),
        ]
    else:
        kpi_vals = [kpi_card("Gudang", select_gudang.value.replace("Gudang ", ""), "belum ada produk dipilih", INDIGO)]
    kpi.text = f"<div style=\"font-family:{FONT};display:flex;flex-wrap:wrap;gap:12px\">{''.join(kpi_vals)}</div>"

    # --- kotak peringatan di sidebar
    if not produk_bar:
        alert_box.text = (f"<div style=\"font-family:{FONT};font-size:13px;color:{MUTED}\">"
                          "Pilih minimal satu produk pada daftar di atas.</div>")
    elif n_restock:
        items = "".join(
            f"<li style=\"margin:3px 0\">{p} <span style=\"color:{MUTED}\">&mdash; rata-rata {v:.0f} unit</span></li>"
            for p, v, x in zip(produk_bar, rata2, perlu) if x
        )
        alert_box.text = (
            f"<div style=\"font-family:{FONT};font-size:13px;background:#FEF2F2;color:#B42318;"
            f"border:1px solid #FECDCA;border-radius:10px;padding:10px 12px\">"
            f"<b>&#9888; {n_restock} produk perlu restock</b>"
            f"<ul style=\"margin:6px 0 0;padding-left:18px;color:{NAVY}\">{items}</ul></div>"
        )
    else:
        alert_box.text = (
            f"<div style=\"font-family:{FONT};font-size:13px;background:#ECFDF3;color:#067647;"
            f"border:1px solid #ABEFC6;border-radius:10px;padding:10px 12px\">"
            f"<b>&#10004; Semua produk terpilih stoknya aman.</b></div>"
        )


def on_widget_change(attr, old, new):
    refresh()


def on_reset(event):
    select_gudang.value = GUDANG[0]
    multi_produk.value = DEFAULT_PRODUK
    date_slider.value = (DATE_MIN, DATE_MAX)
    min_slider.value = DEFAULT_MIN_STOCK
    refresh()


select_gudang.on_change("value", on_widget_change)
multi_produk.on_change("value", on_widget_change)
date_slider.on_change("value_throttled", on_widget_change)
min_slider.on_change("value_throttled", on_widget_change)
btn_reset.on_event("button_click", on_reset)

# ----------------------------------------------------------------------
# 6. LAYOUT & RUN
# ----------------------------------------------------------------------
sidebar = column(
    section_title("&#9881;&#65039; Filter data"),
    select_gudang, multi_produk, date_slider, min_slider, btn_reset,
    section_title("&#128226; Status stok"), alert_box,
    width=330, styles={**CARD_STYLE, "padding": "16px 18px"},
)
charts = column(p_line, p_bar, sizing_mode="stretch_width", spacing=16)
layout = column(
    header, kpi, row(sidebar, charts, sizing_mode="stretch_width", spacing=16), footer,
    sizing_mode="stretch_width", spacing=14, styles={"padding": "18px 26px"},
)

refresh()  # render awal

curdoc().add_root(GlobalInlineStyleSheet(css=(
    "@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');"
    f"html, body {{ background:#F3F5FA; margin:0; font-family:{FONT}; }}"
)))
curdoc().add_root(layout)
curdoc().title = "Monitoring Stok Gudang"
