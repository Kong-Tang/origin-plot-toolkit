from pathlib import Path
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

OUT = Path(__file__).resolve().parent

# HYPOTHETICAL DATA ONLY — NOT DFT RESULTS
# State order: NO2- -> *NO2 -> *NO3 -> NO3-
DATA = {
    "CoWO4":       [0.00, -0.55, -0.90, -0.78],
    "CoWO4-Ov": [0.00, -0.24,  0.28, -0.78],
}

COLORS = ["#CA3433", "#4D5057"]
DISPLAY = [name.replace("4", "$_4$").replace("Ov", "O$_v$") for name in DATA]

# Free-energy change for *NO2 -> *NO3 in each supplied profile.
OX_DG = {k: round(v[2] - v[1], 2) for k, v in DATA.items()}

plt.rcParams.update({
    "font.family": "Arial",
    "font.size": 12,
    "axes.linewidth": 1.25,
    "pdf.fonttype": 42,
    "svg.fonttype": "none",
})

fig, ax = plt.subplots(figsize=(10.2, 6.8))
fig.subplots_adjust(left=0.12, right=0.97, bottom=0.18, top=0.85)

fig.text(0.12, 0.94,
         r"Nitrite oxidation on CoWO$_4$(010) surfaces",
         fontsize=19, fontweight="bold", color="#20242B")
fig.text(0.12, 0.89,
         "HYPOTHETICAL DATA / NOT DFT RESULTS",
         fontsize=11.5, color="#A42D2D", fontweight="bold")

x = [0, 1, 2, 3]
half = 0.22

for (name, y), color in zip(DATA.items(), COLORS):

    # NO2- -> *NO2
    ax.plot([x[0]+half, x[1]-half], [y[0], y[1]],
            color=color, linestyle=(0, (2.5, 2.5)), linewidth=1.5)

    # Horizontal *NO2 plateau
    ax.plot([x[1]-half, x[1]+half], [y[1], y[1]],
            color=color, linewidth=3.2, solid_capstyle="butt")

    # *NO2 -> *NO3
    ax.plot([x[1]+half, x[2]-half], [y[1], y[2]],
            color=color, linestyle=(0, (2.5, 2.5)), linewidth=1.5)

    # Horizontal *NO3 plateau
    ax.plot([x[2]-half, x[2]+half], [y[2], y[2]],
            color=color, linewidth=3.2, solid_capstyle="butt")

    # *NO3 -> NO3-
    ax.plot([x[2]+half, x[3]-half], [y[2], y[3]],
            color=color, linestyle=(0, (2.5, 2.5)), linewidth=1.5)

# Common NO2- and NO3- plateaus
for j in (0, 3):
    val = DATA["CoWO4-Ov"][j]
    assert DATA["CoWO4"][j] == val, "Shared plateaus require equal endpoint energies"
    ax.plot([j-half, j+half], [val, val],
            color="#252A31", linewidth=3.2, solid_capstyle="butt")

# AUTOMATIC Y LIMITS:
# Whenever you change DATA later, the figure automatically leaves room
# above the highest plateau and below the lowest plateau.
all_values = [v for series in DATA.values() for v in series]
data_min = min(all_values)
data_max = max(all_values)
data_range = max(data_max - data_min, 0.5)
padding = max(0.14, 0.10 * data_range)

y_lower = data_min - padding
y_upper = data_max + padding
ax.set_ylim(y_lower, y_upper)

tick_start = int((y_lower - 0.001) / 0.2) - 1
tick_end = int((y_upper + 0.001) / 0.2) + 1
yticks = [round(0.2*i, 2) for i in range(tick_start, tick_end + 1)]
ax.set_yticks(yticks)

ax.set_xlim(-0.38, 3.38)
ax.set_ylabel("Free energy (eV)", fontsize=14.5, labelpad=10)
ax.set_xlabel("Reaction coordinate", fontsize=14.5, labelpad=12)

states = ["NO₂⁻", "*NO₂", "*NO₃", "NO₃⁻"]
ax.set_xticks(x, states)
for tick in ax.get_xticklabels():
    tick.set_fontfamily("DejaVu Sans")

ax.tick_params(axis="x", length=0, pad=11, labelsize=14)
ax.tick_params(axis="y", labelsize=12.5)

ax.legend(
    [Line2D([0], [0], color=c, linewidth=3.0) for c in COLORS],
    DISPLAY,
    loc="lower left",
    frameon=False,
    fontsize=11.5,
    handlelength=2.3
)

stem = OUT / "NO2_NO3_CoWO4_vs_CoWO4_Ov"
fig.savefig(stem.with_suffix(".png"), dpi=350)
fig.savefig(stem.with_suffix(".svg"))
fig.savefig(stem.with_suffix(".pdf"))
plt.close(fig)

print("图已生成：")
print(stem.with_suffix(".png"))
print(stem.with_suffix(".svg"))
print(stem.with_suffix(".pdf"))
print("Oxidation-step dG =", OX_DG)
print("Automatic y-limits =", (round(y_lower, 3), round(y_upper, 3)))


def export_origin(project):
    """Build an editable Origin project on Windows (requires Origin and pywin32)."""
    import win32com.client

    app = win32com.client.DispatchEx("Origin.Application")

    def run(command):
        if not app.Execute(command):
            raise RuntimeError(f"Origin command failed: {command}")

    try:
        app.NewProject()
        run("newbook name:=Energies option:=lsname;")
        run("wks.nCols=3;")
        for col, label in enumerate(["Reaction state", *DATA], 1):
            run(f'wks.col{col}.lname$="{label}";')
        for col in (2, 3):
            run(f'wks.col{col}.unit$="eV";')
            run(f'wks.col{col}.comment$="Hypothetical data / not DFT results";')
        for row, state in enumerate(states, 1):
            run(f'col(A)[{row}]$="{state}";')
            for col, series in zip(("B", "C"), DATA.values()):
                run(f"col({col})[{row}]={series[row-1]};")

        run("newsheet name:=Geometry cols:=6;")
        # Repeat each interior right edge before the transition. The extra
        # row lets a missing value break the solid line between plateaus.
        row = 0
        for state, center in enumerate(x, 1):
            edges = [center-half, center+half]
            if state < len(states):
                edges.append(center+half)
            for edge in edges:
                row += 1
                run(f"col(A)[{row}]={edge}; col(B)[{row}]={state};")
        for column, source in (("C", "B"), ("D", "C")):
            run(f'csetvalue col:=col({column}) formula:="energy[col(B)[i]]" '
                f'script:="range energy=[Energies]1!col({source})" recalculate:=auto;')
        for column, source in (("E", "C"), ("F", "D")):
            run(f'csetvalue col:=col({column}) formula:="mod(i,3)==0 ? NA() : col({source})[i]" '
                'recalculate:=auto;')
        geometry_labels = ["Reaction coordinate", "State index"]
        for segment in ("path", "plateaus"):
            geometry_labels.extend(f"{name} {segment}" for name in DATA)
        for col, label in enumerate(geometry_labels, 1):
            run(f'wks.col{col}.lname$="{label}";')
        for column, series in zip(("E", "F"), DATA.values()):
            for row, value in zip((1, 4, 7, 10), series):
                if abs(app.Evaluate(f"col({column})[{row}]") - value) > 1e-8:
                    raise RuntimeError(f"Incorrect Origin plateau at {column}{row}")

        run("plotxy iy:=[Energies]Geometry!(A,C) plot:=200;")
        graph = app.LTStr("%H")
        for column in ("D", "E", "F"):
            run(f"plotxy iy:=[Energies]Geometry!(A,{column}) plot:=200 ogl:=[{graph}]1!;")
        for plot, color in enumerate(COLORS * 2, 1):
            run(f"range curve{plot}=[{graph}]1!{plot};")
            run(f'set curve{plot} -cl color("{color}");')
            run(f"set curve{plot} -wp {1.5 if plot < 3 else 3.2};")
            run(f"set curve{plot} -d {1 if plot < 3 else 0};")

        run("layer.x.from=-0.38; layer.x.to=3.38; layer.x.inc=1; layer.x.minorTicks=0;")
        run('layer.x.label.type=10; layer.x.label.string$="' + " ".join(states) + '";')
        run(f"layer.y.from={yticks[0]}; layer.y.to={yticks[-1]}; layer.y.inc=0.2;")
        run("label -xl Reaction coordinate; label -yl Free energy (eV);")
        run("page.basecolor=color(white); page.connect=0;")
        origin_names = [name.replace("4", r"\-(4)").replace("Ov", r"O\-(v)") for name in DATA]
        legend_text = "\r\n".join(rf"\l({plot}) {name}" for plot, name in enumerate(origin_names, 3))
        run(f'legend.text$="{legend_text}";')
        run("legend.fsize=16; legend.background=0; legend.x1=-0.30; legend.y1=0.55;")
        run(r'label -p 5 5 -n FigHeading "Nitrite oxidation on CoWO\-(4)(010) surfaces";')
        run("FigHeading.fsize=22; FigHeading.x1=layer.x.from; FigHeading.y1=layer.y.to+0.19;")
        run('label -p 5 5 -n DataNotice "HYPOTHETICAL DATA / NOT DFT RESULTS";')
        run("DataNotice.fsize=13; DataNotice.color=2; DataNotice.x1=layer.x.from; DataNotice.y1=layer.y.to+0.08;")
        for label in ("FigHeading", "DataNotice", "legend", "xb", "yl"):
            run(f"{label}.font=font(Arial);")
        run("win -z;")
        if not app.Save(str(project)):
            raise RuntimeError(f"Could not save {project}")
    finally:
        app.Exit()


if __name__ == "__main__" and "--origin" in sys.argv:
    import os

    origin_project = stem.with_suffix(".opju")
    export_origin(origin_project)
    print(origin_project)
