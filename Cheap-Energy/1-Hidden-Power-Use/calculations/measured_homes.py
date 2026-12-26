"""How much power do real German houses take at night? 74 measured single-family houses, every 15 minutes of the year 2010.

Data: Tjaden, Bergner, Weniger, Quaschning: Representative electrical load profiles of residential buildings in Germany,
HTW Berlin, license CC BY-NC 4.0, https://solar.htw-berlin.de/elektrische-lastprofile-fuer-wohngebaeude/
The data are not in this repository. Download MAT_74_Loadprofiles_1min_W_var.mat (186 MB, the password is on that page), then:
    python measured_homes.py path/to/MAT_74_Loadprofiles_1min_W_var.mat      (needs numpy and scipy)
"""
import json, os, sys

import numpy as np
from scipy.io import loadmat

raw = loadmat(sys.argv[1], variable_names=["PL1", "PL2", "PL3"])
power = sum(raw[k].astype(np.float32) for k in ("PL1", "PL2", "PL3"))                   # W, minutes x homes
kwh = power.sum(0) / 60000; quarter = power.reshape(365, 96, 15, 74).mean(2)            # the meters measured every 15 minutes
pct = lambda x, p=(10, 25, 50, 75, 90): [int(round(v)) for v in np.percentile(x, p)]

# 1. Is the file read correctly? The study prints 4.7 MWh as the mean and shows about 52 W per MWh as the lowest point of the mean day.
day = (quarter.mean(0) / kwh * 1000).mean(1)
print(f"check: mean {kwh.mean():.0f} kWh, from {kwh.min():.0f} to {kwh.max():.0f}; mean day: lowest {day.min():.1f} W per MWh at {day.argmin() / 4} h, highest {day.max():.0f} at {day.argmax() / 4} h")

# 2. Night load of every home: mean from 1 to 5 am, then the middle night of the year.
nights = quarter[:, 4:20].mean(1); typical = np.median(nights, 0); quiet = np.percentile(nights, 10, 0)
edges = list(range(25, 426, 25)); hist = [int(v) for v in np.histogram(np.minimum(quiet, 424), edges)[0]]
print("quiet night, W: the lowest tenth of the nights of every home:", pct(quiet), "| lowest and highest home:", quiet.min().round(), quiet.max().round())
print("share of the yearly use when the quiet night runs all year, %:", pct(quiet * 8.76 / kwh * 100))
print("typical night, W (10, 25, 50, 75, 90 % of the homes):", pct(typical), "| per 1,000 kWh a year:", pct(typical / kwh * 1000))
print("share of the yearly use when it runs all year, %:", pct(typical * 8.76 / kwh * 100), "| lowest and highest home:", typical.min().round(), typical.max().round())
print("quiet night, homes per 25 W from 25 W (last class: 400 W and more):", hist)

# 3. How many nights must one measure? Lowest of n nights in a row against the quiet nights (lowest tenth) of the same home.
rng = np.random.default_rng(1); err = {}
for n in (1, 2, 3, 5, 7):
    e = np.concatenate([[nights[a:a + n, h].min() / quiet[h] - 1 for a in rng.integers(0, 365 - n, 400)] for h in range(74)])
    err[n] = dict(middle=round(float(np.median(e)), 2), one_in_ten_above=round(float(np.percentile(e, 90)), 2)); print(f"lowest of {n} nights: middle case {np.median(e):+.0%}, one case in ten more than {np.percentile(e, 90):+.0%} too high, one in ten below {np.percentile(e, 10):+.0%}")

json.dump(dict(evidence="[MEASURED] by the IZES field test in 2010, evaluated here", homes=74, mean_kwh=round(float(kwh.mean())), typical_night_W=dict(zip(("p10", "p25", "p50", "p75", "p90"), pct(typical))),
               quiet_night_W=dict(zip(("p10", "p25", "p50", "p75", "p90"), pct(quiet))), per_1000_kwh_W=dict(zip(("p10", "p25", "p50", "p75", "p90"), pct(typical / kwh * 1000))),
               quiet_share_of_year_percent=dict(zip(("p10", "p25", "p50", "p75", "p90"), pct(quiet * 8.76 / kwh * 100))), quiet_night_histogram=dict(from_W=25, step_W=25, homes=hist), lowest_of_n_nights=err,
               source="Tjaden et al., HTW Berlin, CC BY-NC 4.0"), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "measured_homes.json"), "w"), indent=1)
