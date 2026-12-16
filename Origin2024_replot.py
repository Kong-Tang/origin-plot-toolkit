# -*- coding: utf-8 -*-
"""Origin 2024 embedded Python script (Code Builder -> F5).

Put this .py together with standard_curve.csv and optionally spectrum_full.csv.
The script generates editable Origin worksheets and graphs, PNG, and OPJU.
If spectrum_full.csv does not exist, no full scan figure is fabricated.
"""

from pathlib import Path
import csv
import math
import originpro as op

HERE = Path(__file__).resolve().parent if '__file__' in globals() else Path.cwd()
OUTPUT = HERE / 'Origin_Output'
OUTPUT.mkdir(exist_ok=True)


def read_xy(file_path):
    with file_path.open('r', encoding='utf-8-sig', newline='') as f:
        rows = list(csv.reader(f))
    if len(rows) < 3:
        raise ValueError('CSV requires a header and at least two data rows: ' + str(file_path))
    xs, ys = [], []
    for row in rows[1:]:
        if len(row) < 2 or not row[0].strip() or not row[1].strip():
            continue
        xs.append(float(row[0]))
        ys.append(float(row[1]))
    return xs, ys


x, y = read_xy(HERE / 'standard_curve.csv')
n = len(x)
mx, my = sum(x) / n, sum(y) / n
ssx = sum((v-mx)**2 for v in x)
ssy = sum((v-my)**2 for v in y)
sxy = sum((a-mx)*(b-my) for a,b in zip(x,y))
slope = sxy / ssx
intercept = my - slope * mx
R = sxy / math.sqrt(ssx * ssy)
sample_A = 0.355
sample_c = (sample_A - intercept) / slope

# Preserve raw measurements separately from calculated model values.
wks = op.new_sheet('w', lname='Calibration raw data - 257 nm')
wks.from_list(0, x, lname='Concentration', units='ug/mL', axis='X')
wks.from_list(1, y, lname='Absorbance', axis='Y')
wks.from_list(2, [slope*t + intercept for t in x], lname='Fitted A', axis='N')
wks.from_list(3, [obs-(slope*t+intercept) for t,obs in zip(x,y)], lname='Residual A', axis='N')

# 121 points to draw a smooth straight regression line (not extra measurements).
xmin, xmax = min(x), max(x)
xx = [xmin + (xmax-xmin)*i/120 for i in range(121)]
yy = [slope*t + intercept for t in xx]
wfit = op.new_sheet('w', lname='Linear regression calculated line')
wfit.from_list(0, xx, lname='Concentration', units='ug/mL', axis='X')
wfit.from_list(1, yy, lname='Predicted Absorbance', axis='Y')

wunknown = op.new_sheet('w', lname='Unknown sample 257 nm')
wunknown.from_list(0, [sample_c], lname='Concentration', units='ug/mL', axis='X')
wunknown.from_list(1, [sample_A], lname='Absorbance', axis='Y')

# Figure 1: input standards + model line + independent unknown sample.
graph = op.new_graph(template='scatter')
layer = graph[0]
p_measured = layer.add_plot(wks, coly=1, colx=0, type='s')
p_measured.color = '#1F4E79'
p_fit = layer.add_plot(wfit, coly=1, colx=0, type='line')
p_fit.color = '#222222'
p_unknown = layer.add_plot(wunknown, coly=1, colx=0, type='s')
p_unknown.color = '#C53F3F'
layer.axis('x').title = 'Concentration (ug/mL)'
layer.axis('y').title = 'Absorbance (A)'
layer.set_xlim(0, 12.5, 2)
layer.set_ylim(-0.05, 1.0, 0.2)
try:
    layer.label('Legend').text = r'\l(1) Standards   \l(2) Linear fit   \l(3) Unknown'
except Exception:
    pass  # The graph remains valid; the legend can be set manually.

png_cal = graph.save_fig(str(OUTPUT / 'Calibration_257nm.png'), type='png', width=1600)
print('Calibration: A=%.7f*C%+.7f, R=%.6f, R2=%.6f' % (slope, intercept, R, R**2))
print('Unknown: A=%.3f, C=%.6f ug/mL' % (sample_A, sample_c))
print('Calibration plot export:', png_cal)

# Optional full real scan: spectrum_full.csv has Wavelength_nm,Absorbance headers.
full_csv = HERE / 'spectrum_full.csv'
if full_csv.exists():
    wavelength, scan_abs = read_xy(full_csv)
    zipped = sorted(zip(wavelength, scan_abs))
    wavelength, scan_abs = map(list, zip(*zipped))
    wspectrum = op.new_sheet('w', lname='Full UV scan - actual exported data')
    wspectrum.from_list(0, wavelength, lname='Wavelength', units='nm', axis='X')
    wspectrum.from_list(1, scan_abs, lname='Absorbance', axis='Y')
    gp = op.new_graph(template='line')
    g = gp[0]
    line = g.add_plot(wspectrum, coly=1, colx=0, type='line')
    line.color = '#1F4E79'
    g.axis('x').title = 'Wavelength (nm)'
    g.axis('y').title = 'Absorbance (A)'
    g.rescale()
    print('UV full spectrum export:', gp.save_fig(str(OUTPUT / 'UV_Spectrum.png'), type='png', width=1600))
else:
    print('No full UV scan exported: spectrum_full.csv absent. Full spectrum was not recreated.')

project_path = OUTPUT / 'UV_Demo_257nm.opju'
if not op.save(str(project_path)):
    print('WARNING: Origin project save returned False; use File > Save Project As.')
else:
    print('Editable Origin project:', project_path)
