"""Export the combined-record administration W1 comparison for publication."""
import argparse
import json
import re
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.colors import PowerNorm
import numpy as np

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--wide', action='store_true')
args = parser.parse_args()
root = Path(__file__).resolve().parent
metrics = json.loads((root/'polarization_metrics_Dec11.json').read_text())['byUnit']['combined']
all_pairs = np.array(metrics['wasserstein'])
nonzero = np.array(metrics['wassersteinNonzero'])
values = np.where(np.triu(np.ones((4, 4), dtype=bool), 1), all_pairs, nonzero)
np.fill_diagonal(values, np.nan)
# Match dashboard CSS pixels using 72-point / 96-pixel conversion for print.
font = {role: float(size)*72/96 for role, size in re.findall(
    r'--font-chart-(axis|tick|cell|legend|caption):\s*([\d.]+)px',
    (root/'dec11_typography.css').read_text())}
plt.rcParams.update({'font.family': 'sans-serif', 'font.sans-serif': ['DejaVu Sans'],
    'font.size': font['tick'], 'mathtext.fontset': 'dejavusans'})
fig, ax = plt.subplots(figsize=(4.7, 3.2) if args.wide else (4.4, 3.8),
    dpi=400, layout='constrained')
cmap = plt.get_cmap('PuBu').copy()
cmap.set_bad('#F1F5F9')
image = ax.imshow(values, cmap=cmap, norm=PowerNorm(gamma=1.6, vmin=0, vmax=.24),
    interpolation='none', aspect='auto' if args.wide else 'equal')
for i in range(4):
    ax.add_patch(Rectangle((i-.5, i-.5), 1, 1, facecolor='#F1F5F9', edgecolor='none'))
    for j in range(4):
        if i != j:
            value = values[i, j]
            ax.text(j, i, f'{value:.3f}', ha='center', va='center', fontsize=font['cell'],
                color='white' if value >= .15 else '#1E293B')
ax.plot([-.5, 3.5], [-.5, 3.5], color='#94A3B8', linewidth=.65)
names = ['Obama', 'Trump I', 'Biden', 'Trump II']
ax.set_xticks(range(4), names, rotation=0, ha='center')
ax.set_yticks(range(4), names)
ax.tick_params(length=0, pad=5, colors='#1E293B')
for spine in ax.spines.values():
    spine.set_visible(False)
ax.annotate('Upper: All valid pairs', xy=(1, 1), xycoords='axes fraction',
    xytext=(0, 6), textcoords='offset points', ha='right', va='bottom',
    fontsize=font['caption'], color='#475569')
lower = ax.annotate('Lower: Both axes nonzero', xy=(0, 0), xycoords='axes fraction',
    xytext=(0, -24), textcoords='offset points', ha='left', va='top',
    fontsize=font['caption'], color='#475569')
bar = fig.colorbar(image, ax=ax, fraction=.045, pad=.035, ticks=[0, .06, .12, .18, .24])
bar.ax.set_title(r'$W_1$', fontsize=font['axis'], fontweight=500, pad=6)
bar.ax.set_yticklabels(['0.00', '0.06', '0.12', '0.18', '0.24'])
bar.ax.tick_params(length=0, labelsize=font['tick'], pad=3)
bar.outline.set_visible(False)
fig.canvas.draw()
renderer = fig.canvas.get_renderer()
tick_bottom = min(label.get_window_extent(renderer).y0 for label in ax.get_xticklabels())
tick_depth_points = (ax.get_window_extent(renderer).y0-tick_bottom)*72/fig.dpi
lower.set_position((0, -tick_depth_points-6))
output = root/'exports'/('wasserstein_split_heatmap_wide.png' if args.wide
    else 'wasserstein_split_heatmap.png')
fig.savefig(output, dpi=400, bbox_inches='tight', pad_inches=.03, facecolor='white')
plt.close(fig)
print(output)
