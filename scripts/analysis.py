"""US hospital capacity analysis (HHS data, Jan 2022 - Apr 2024).
Reads data/Hospital_Capacity_Clean.xlsx, prints every number used in the README
and draws the charts in images/. Run from the repo root:  python scripts/analysis.py
"""
import pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

DATA = "data/Hospital_Capacity_Clean.xlsx"
INK, MUTED, GRID, ACCENT, SECOND = "#1f2937", "#6b7280", "#e5e7eb", "#0f766e", "#b45309"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": GRID,
    "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED, "axes.grid": True,
    "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
    "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 150})

d = pd.read_excel(DATA)
d["date"] = pd.to_datetime(d["date"])

# ---- valid-row flags: numerator and denominator must come from the same reporting base
d["beds_ok"] = (d.inpatient_beds_coverage == d.inpatient_beds_used_coverage) & (d.inpatient_beds_coverage > 0)
d["icu_ok"] = (d.total_staffed_adult_icu_beds_coverage == d.staffed_adult_icu_bed_occupancy_coverage) & (d.total_staffed_adult_icu_beds_coverage > 0)

f = d[d.beds_ok]
nat = f.groupby("date")[["inpatient_beds", "inpatient_beds_used"]].sum()
nat["occ"] = nat.inpatient_beds_used / nat.inpatient_beds

icu = d[d.icu_ok].groupby("date")[["total_staffed_adult_icu_beds", "staffed_adult_icu_bed_occupancy"]].sum()
icu["occ"] = icu.staffed_adult_icu_bed_occupancy / icu.total_staffed_adult_icu_beds

covid = d[d.inpatient_beds_used_covid_coverage > 0].groupby("date").inpatient_beds_used_covid.sum()

sh = d.groupby("date")[["critical_staffing_shortage_today_yes", "critical_staffing_shortage_today_no",
                        "critical_staffing_shortage_today_not_reported"]].sum()
sh.columns = ["yes", "no", "nr"]
sh["shortage_share"] = sh.yes / (sh.yes + sh.no)
sh["not_reported_share"] = sh.nr / (sh.yes + sh.no + sh.nr)

last = d.date.max()
top = f[f.date == last].copy()
top["occ"] = top.inpatient_beds_used / top.inpatient_beds
top = top.sort_values("occ", ascending=False)
mm = d[~d.beds_ok].groupby("state").size().sort_values(ascending=False)

# ---- numbers for the README
print("rows", len(d), "| jurisdictions", d.state.nunique(), "| Sundays", d.date.nunique(), "|", d.date.min().date(), "to", last.date())
print("coverage mismatch rows", int((~d.beds_ok).sum()), f"= {(~d.beds_ok).mean():.2%}")
print("national occupancy (valid rows): first %.1f%% | latest %.1f%% | max %.1f%% on %s | min %.1f%% on %s" % (
    nat.occ.iloc[0]*100, nat.occ.iloc[-1]*100, nat.occ.max()*100, nat.occ.idxmax().date(), nat.occ.min()*100, nat.occ.idxmin().date()))
allrows = d.groupby("date")[["inpatient_beds", "inpatient_beds_used"]].sum(); allrows["occ"] = allrows.inpatient_beds_used/allrows.inpatient_beds
print("same peak date, all rows: %.2f%% vs valid rows %.2f%%" % (allrows.occ.loc[nat.occ.idxmax()]*100, nat.occ.max()*100))
print("ICU occupancy: first %.1f%% | peak %.1f%% on %s | latest %.1f%%" % (icu.occ.iloc[0]*100, icu.occ.max()*100, icu.occ.idxmax().date(), icu.occ.iloc[-1]*100))
print("COVID beds: first %d | peak %d on %s | latest %d" % (covid.iloc[0], covid.max(), covid.idxmax().date(), covid.iloc[-1]))
print("shortage share first %.1f%% latest %.1f%% | not reported first %.0f%% latest %.0f%%" % (
    sh.shortage_share.iloc[0]*100, sh.shortage_share.iloc[-1]*100, sh.not_reported_share.iloc[0]*100, sh.not_reported_share.iloc[-1]*100))
print("top 5 states", last.date(), [(s, round(o*100, 1)) for s, o in zip(top.state[:5], top.occ[:5])])
print("most mismatch rows", mm.head(5).to_dict())

def finish(ax, title, sub, note=None):
    ax.set_title(title, loc="left", fontsize=12.5, fontweight="bold", color=INK, pad=22)
    ax.text(0, 1.03, sub, transform=ax.transAxes, fontsize=9, color=MUTED, va="bottom")
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 7])); ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    ax.set_xlabel(""); ax.set_ylabel("")
    if note: ax.figure.text(0.01, 0.01, note, fontsize=7.5, color=MUTED)

def line(ax, s, color=ACCENT, pct=True):
    ax.plot(s.index, s.values * (100 if pct else 1), color=color, lw=2)

def mark(ax, x, y, text, dy=10, color=INK):
    ax.scatter([x], [y], s=34, color=ACCENT, edgecolor="white", linewidth=1.5, zorder=5)
    ax.annotate(text, (x, y), textcoords="offset points", xytext=(0, dy), ha="center", fontsize=8.5, color=color)

SRC = "Source: HHS hospital capacity data (datahub.hhs.gov). Weekly Sunday snapshots, 54 jurisdictions."

# 1 national occupancy
fig, ax = plt.subplots(figsize=(8, 4.2)); line(ax, nat.occ)
ax.set_ylim(60, 82); ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
mark(ax, nat.occ.idxmax(), nat.occ.max()*100, f"Peak {nat.occ.max():.1%}")
mark(ax, nat.occ.index[-1], nat.occ.iloc[-1]*100, f"{nat.occ.iloc[-1]:.1%}", dy=-16)
finish(ax, "Hospital beds stayed 68-77% full", "National inpatient bed occupancy, rows with matching coverage only", SRC)
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig("images/01_national_occupancy.png"); plt.close()

# 2 top states
fig, ax = plt.subplots(figsize=(8, 4.2)); t = top.head(10).iloc[::-1]
bars = ax.barh(t.state, t.occ*100, color=ACCENT, height=0.62)
for b, v in zip(bars, t.occ): ax.text(b.get_width()+0.4, b.get_y()+b.get_height()/2, f"{v:.1%}", va="center", fontsize=8.5, color=INK)
ax.set_xlim(0, 100); ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0f}%"); ax.grid(axis="y", visible=False)
ax.set_title("Rhode Island and Massachusetts were fullest", loc="left", fontsize=12.5, fontweight="bold", color=INK, pad=22)
ax.text(0, 1.03, f"Top 10 jurisdictions by inpatient occupancy, {last:%d %b %Y}", transform=ax.transAxes, fontsize=9, color=MUTED)
fig.text(0.01, 0.01, SRC, fontsize=7.5, color=MUTED); fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig("images/02_top_states_latest.png"); plt.close()

# 3 ICU
fig, ax = plt.subplots(figsize=(8, 4.2)); line(ax, icu.occ)
ax.set_ylim(60, 85); ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
mark(ax, icu.occ.idxmax(), icu.occ.max()*100, f"Peak {icu.occ.max():.1%}")
mark(ax, icu.occ.index[-1], icu.occ.iloc[-1]*100, f"{icu.occ.iloc[-1]:.1%}", dy=-16)
finish(ax, "Adult ICU pressure peaked in January 2022", "National adult ICU bed occupancy, rows with matching coverage only", SRC)
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig("images/03_icu_occupancy.png"); plt.close()

# 4 COVID beds
fig, ax = plt.subplots(figsize=(8, 4.2))
ax.fill_between(covid.index, covid.values/1000, color=ACCENT, alpha=0.18); ax.plot(covid.index, covid.values/1000, color=ACCENT, lw=2)
ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}k"); ax.set_ylim(0, 175)
mark(ax, covid.idxmax(), covid.max()/1000, f"Peak {covid.max():,.0f}")
mark(ax, covid.index[-1], covid.iloc[-1]/1000, f"{covid.iloc[-1]:,.0f}", dy=10)
finish(ax, "COVID patients in beds fell about 96% from the peak", "Inpatient beds occupied by COVID patients, all reporting jurisdictions", SRC)
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig("images/04_covid_beds.png"); plt.close()

# 5 staffing reporting
fig, ax = plt.subplots(figsize=(8, 4.2))
ax.plot(sh.index, sh.shortage_share*100, color=ACCENT, lw=2); ax.plot(sh.index, sh.not_reported_share*100, color=SECOND, lw=2)
ax.set_ylim(0, 100); ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
ax.text(sh.index[-1], sh.not_reported_share.iloc[-1]*100+3, "Did not report", color=SECOND, fontsize=9, ha="right", fontweight="bold")
ax.text(sh.index[-1], sh.shortage_share.iloc[-1]*100+3, "Critical shortage (of those who answered)", color=ACCENT, fontsize=9, ha="right", fontweight="bold")
finish(ax, "Staffing answers dried up, so trends are unreliable", "Share of hospitals reporting a critical staffing shortage vs share that did not answer", SRC)
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig("images/05_staffing_reporting.png"); plt.close()

# 6 mismatch by state
fig, ax = plt.subplots(figsize=(8, 4.2)); m = mm.head(10).iloc[::-1]
bars = ax.barh(m.index, m.values, color=SECOND, height=0.62)
for b, v in zip(bars, m.values): ax.text(b.get_width()+0.3, b.get_y()+b.get_height()/2, f"{v}", va="center", fontsize=8.5, color=INK)
ax.grid(axis="y", visible=False)
ax.set_title(f"{(~d.beds_ok).sum()} of {len(d):,} rows ({(~d.beds_ok).mean():.2%}) mix reporting bases", loc="left", fontsize=12.5, fontweight="bold", color=INK, pad=22)
ax.text(0, 1.03, "Rows where beds and beds-used coverage differ, top 10 jurisdictions (count of weekly rows)", transform=ax.transAxes, fontsize=9, color=MUTED)
fig.text(0.01, 0.01, SRC, fontsize=7.5, color=MUTED); fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig("images/06_coverage_mismatch.png"); plt.close()
print("charts written to images/")
