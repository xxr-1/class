from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


def generate_demo_flow(stations_path: Path, output_path: Path, days: int = 35, seed: int = 42) -> Path:
    """Generate a reproducible 30-minute sample with realistic commuting peaks."""
    rng = np.random.default_rng(seed)
    stations = pd.read_csv(stations_path).loc[:, ["stationID", "lon", "lat"]]
    dates = pd.date_range("2017-05-01", periods=days, freq="D")
    slots = np.arange(0, 144, 3, dtype=np.int16)
    hour = slots / 6.0
    morning = np.exp(-0.5 * ((hour - 8.25) / 1.15) ** 2)
    evening = np.exp(-0.5 * ((hour - 18.0) / 1.35) ** 2)
    midday = 0.35 * np.exp(-0.5 * ((hour - 13.0) / 2.4) ** 2)
    rows: list[pd.DataFrame] = []
    center_dist = np.hypot(stations.lon - 121.47, stations.lat - 31.23)
    centrality = np.exp(-center_dist * 8).to_numpy()
    scale = rng.lognormal(3.25, 0.42, len(stations)) * (0.7 + 0.8 * centrality)
    direction = np.clip(centrality + rng.normal(0, 0.18, len(stations)), 0.05, 0.95)

    for date in dates:
        workday = date.weekday() < 5
        weather = 0.87 if date.day in {2, 4, 12, 23} else 1.0
        if workday:
            in_shape = 0.20 + midday + morning[None, :] * direction[:, None] + evening[None, :] * (1 - direction[:, None])
            out_shape = 0.20 + midday + morning[None, :] * (1 - direction[:, None]) + evening[None, :] * direction[:, None]
        else:
            leisure = 0.55 * np.exp(-0.5 * ((hour - 15.0) / 3.2) ** 2)
            in_shape = out_shape = 0.22 + leisure
        lam_in = np.maximum(scale[:, None] * in_shape * weather, 0.2)
        lam_out = np.maximum(scale[:, None] * out_shape * weather, 0.2)
        n_station, n_slot = lam_in.shape
        frame = pd.DataFrame({
            "date": int(date.strftime("%Y%m%d")),
            "timeslot": np.tile(slots, n_station),
            "startTime": np.tile([f"{int(h):02d}{int((h % 1) * 60):02d}00" for h in hour], n_station),
            "endTime": "",
            "station": np.repeat(stations.stationID.to_numpy(), n_slot),
            "inFlow": rng.poisson(lam_in).ravel(),
            "outFlow": rng.poisson(lam_out).ravel(),
        })
        rows.append(frame)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    pd.concat(rows, ignore_index=True).to_csv(output_path, index=False)
    return output_path

