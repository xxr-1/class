from __future__ import annotations

import json
from pathlib import Path

import folium
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from folium.plugins import HeatMap
from sklearn.cluster import KMeans
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score, silhouette_score
from sklearn.preprocessing import StandardScaler

REQUIRED = {"date", "timeslot", "station", "inFlow", "outFlow"}


def _normalize_columns(frame: pd.DataFrame) -> pd.DataFrame:
    aliases = {"stationID": "station", "Station": "station", "inflow": "inFlow", "outflow": "outFlow"}
    frame = frame.rename(columns={c: aliases.get(c.strip(), c.strip()) for c in frame.columns})
    missing = REQUIRED.difference(frame.columns)
    if missing:
        raise ValueError(f"客流文件缺少字段: {sorted(missing)}")
    frame = frame.loc[:, ["date", "timeslot", "station", "inFlow", "outFlow"]].copy()
    frame["date"] = pd.to_datetime(frame["date"].astype(str), format="%Y%m%d", errors="coerce")
    for col in ["timeslot", "station", "inFlow", "outFlow"]:
        frame[col] = pd.to_numeric(frame[col], errors="coerce")
    frame = frame.dropna().query("inFlow >= 0 and outFlow >= 0 and timeslot >= 0 and timeslot < 144")
    frame["station"] = frame["station"].astype("int32")
    frame["hour"] = (frame["timeslot"] // 6).astype("int8")
    frame["totalFlow"] = frame["inFlow"] + frame["outFlow"]
    return frame


def load_and_aggregate(path: Path, chunksize: int = 500_000) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Read a large official CSV in chunks, retaining only compact aggregates."""
    hourly_parts, station_parts = [], []
    raw_rows = valid_rows = 0
    for chunk in pd.read_csv(path, chunksize=chunksize):
        raw_rows += len(chunk)
        clean = _normalize_columns(chunk)
        valid_rows += len(clean)
        hourly_parts.append(clean.groupby(["date", "hour"], as_index=False)[["inFlow", "outFlow", "totalFlow"]].sum())
        station_parts.append(clean.groupby(["station", "hour"], as_index=False)[["inFlow", "outFlow", "totalFlow"]].sum())
    if not hourly_parts:
        raise ValueError("客流文件为空")
    hourly = pd.concat(hourly_parts).groupby(["date", "hour"], as_index=False).sum()
    station_hour = pd.concat(station_parts).groupby(["station", "hour"], as_index=False).sum()
    quality = {"raw_rows": raw_rows, "valid_rows": valid_rows, "dropped_rows": raw_rows - valid_rows,
               "date_start": str(hourly.date.min().date()), "date_end": str(hourly.date.max().date())}
    return hourly, station_hour, quality


def enrich_calendar(hourly: pd.DataFrame, weather_path: Path | None, calendar_path: Path | None) -> pd.DataFrame:
    data = hourly.copy()
    data["weekday"] = data.date.dt.weekday
    data["is_workday"] = (data.weekday < 5).astype(int)
    if calendar_path and calendar_path.exists():
        cal = pd.read_csv(calendar_path)
        cal["date"] = pd.to_datetime(cal.date.astype(str), format="%Y%m%d")
        flag = "isWorday" if "isWorday" in cal.columns else "isWorkday"
        data = data.drop(columns="is_workday").merge(cal[["date", flag]].rename(columns={flag: "is_workday"}), on="date", how="left")
        data["is_workday"] = data.is_workday.fillna((data.weekday < 5).astype(int)).astype(int)
    if weather_path and weather_path.exists():
        weather = pd.read_csv(weather_path)
        weather["date"] = pd.to_datetime(weather.date.astype(str), format="%Y%m%d")
        keep = [c for c in ["date", "temperature_2m_mean", "precipitation_sum", "wind_speed_10m_max"] if c in weather]
        data = data.merge(weather[keep], on="date", how="left")
    return data


def descriptive_tables(hourly: pd.DataFrame, station_hour: pd.DataFrame, stations: pd.DataFrame, out: Path) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    hourly.describe(include="all").to_csv(out / "descriptive_statistics.csv", encoding="utf-8-sig")
    daily = hourly.groupby("date", as_index=False)[["inFlow", "outFlow", "totalFlow"]].sum()
    daily.to_csv(out / "daily_flow.csv", index=False, encoding="utf-8-sig")
    station = station_hour.groupby("station", as_index=False)[["inFlow", "outFlow", "totalFlow"]].sum()
    station = station.merge(stations[["stationID", "name", "lon", "lat"]], left_on="station", right_on="stationID", how="left")
    station.sort_values("totalFlow", ascending=False).to_csv(out / "station_ranking.csv", index=False, encoding="utf-8-sig")
    return {"total_passenger_events": int(hourly.totalFlow.sum()), "average_daily_flow": float(daily.totalFlow.mean()),
            "peak_hour": int(hourly.groupby("hour").totalFlow.mean().idxmax()), "top_station": str(station.loc[station.totalFlow.idxmax(), "name"]),
            "station_count": int(station.station.nunique()), "day_count": int(daily.date.nunique())}


def cluster_stations(station_hour: pd.DataFrame, out: Path, n_clusters: int = 4) -> tuple[pd.DataFrame, float]:
    features = station_hour.pivot_table(index="station", columns="hour", values=["inFlow", "outFlow"], aggfunc="sum", fill_value=0)
    row_sum = features.sum(axis=1).replace(0, 1)
    normalized = features.div(row_sum, axis=0)
    x = StandardScaler().fit_transform(normalized)
    k = max(2, min(n_clusters, len(features) - 1))
    model = KMeans(n_clusters=k, random_state=42, n_init=20)
    labels = model.fit_predict(x)
    score = float(silhouette_score(x, labels)) if len(features) > k else float("nan")
    result = pd.DataFrame({"station": features.index.astype(int), "cluster": labels})
    result.to_csv(out / "station_clusters.csv", index=False, encoding="utf-8-sig")
    return result, score


def predict_flow(hourly: pd.DataFrame, out: Path) -> tuple[pd.DataFrame, dict]:
    data = hourly.sort_values(["date", "hour"]).copy()
    data["time_index"] = (data.date - data.date.min()).dt.days * 24 + data.hour
    data["sin_hour"] = np.sin(2 * np.pi * data.hour / 24)
    data["cos_hour"] = np.cos(2 * np.pi * data.hour / 24)
    features = ["hour", "weekday", "is_workday", "sin_hour", "cos_hour", "time_index"]
    for optional in ["temperature_2m_mean", "precipitation_sum", "wind_speed_10m_max"]:
        if optional in data and data[optional].notna().any():
            data[optional] = data[optional].fillna(data[optional].median())
            features.append(optional)
    unique_dates = np.sort(data.date.unique())
    cutoff = unique_dates[max(1, int(len(unique_dates) * 0.8)) - 1]
    train, test = data[data.date <= cutoff], data[data.date > cutoff]
    if test.empty:
        test = train.tail(max(1, len(train) // 5)); train = train.iloc[:-len(test)]
    model = RandomForestRegressor(n_estimators=180, min_samples_leaf=2, random_state=42, n_jobs=-1)
    model.fit(train[features], train.totalFlow)
    pred = model.predict(test[features])
    result = test[["date", "hour", "totalFlow"]].copy(); result["prediction"] = pred
    result.to_csv(out / "flow_predictions.csv", index=False, encoding="utf-8-sig")
    metrics = {"MAE": float(mean_absolute_error(test.totalFlow, pred)), "RMSE": float(mean_squared_error(test.totalFlow, pred) ** 0.5),
               "R2": float(r2_score(test.totalFlow, pred)), "train_days": int(train.date.nunique()), "test_days": int(test.date.nunique())}
    return result, metrics


def make_figures(hourly: pd.DataFrame, station_hour: pd.DataFrame, clusters: pd.DataFrame, predictions: pd.DataFrame, out: Path) -> None:
    sns.set_theme(style="whitegrid", context="notebook")
    daily = hourly.groupby("date", as_index=False).totalFlow.sum()
    fig, ax = plt.subplots(figsize=(12, 4)); ax.plot(daily.date, daily.totalFlow, color="#1479c9")
    ax.set(title="Daily Shanghai metro passenger flow", xlabel="Date", ylabel="Entries + exits"); fig.autofmt_xdate(); fig.tight_layout(); fig.savefig(out / "01_daily_flow.png", dpi=180); plt.close(fig)
    profile = hourly.groupby(["is_workday", "hour"], as_index=False).totalFlow.mean()
    profile["day_type"] = profile.is_workday.map({0: "Non-workday", 1: "Workday"})
    fig, ax = plt.subplots(figsize=(9, 4)); sns.lineplot(profile, x="hour", y="totalFlow", hue="day_type", marker="o", ax=ax)
    ax.set(title="Hourly flow profile: workday vs non-workday", xlabel="Hour", ylabel="Mean passenger flow"); fig.tight_layout(); fig.savefig(out / "02_hourly_pattern.png", dpi=180); plt.close(fig)
    merged = station_hour.merge(clusters, on="station")
    shapes = merged.groupby(["cluster", "hour"], as_index=False).totalFlow.mean()
    fig, ax = plt.subplots(figsize=(9, 5)); sns.lineplot(shapes, x="hour", y="totalFlow", hue="cluster", palette="tab10", ax=ax)
    ax.set(title="Station cluster temporal profiles", xlabel="Hour", ylabel="Mean flow"); fig.tight_layout(); fig.savefig(out / "03_cluster_profiles.png", dpi=180); plt.close(fig)
    fig, ax = plt.subplots(figsize=(12, 4)); actual = predictions.assign(ts=lambda x: x.date + pd.to_timedelta(x.hour, unit="h"))
    ax.plot(actual.ts, actual.totalFlow, label="Actual"); ax.plot(actual.ts, actual.prediction, label="Predicted")
    ax.set(title="Passenger flow prediction on time-based test set", xlabel="Time", ylabel="Passenger flow"); ax.legend(); fig.autofmt_xdate(); fig.tight_layout(); fig.savefig(out / "04_prediction.png", dpi=180); plt.close(fig)


def make_map(stations: pd.DataFrame, station_hour: pd.DataFrame, clusters: pd.DataFrame, out: Path) -> None:
    totals = station_hour.groupby("station", as_index=False).totalFlow.sum().merge(clusters, on="station")
    data = stations.merge(totals, left_on="stationID", right_on="station", how="inner")
    center = [float(data.lat.mean()), float(data.lon.mean())]
    metro_map = folium.Map(location=center, zoom_start=10, tiles="CartoDB positron")
    HeatMap(data[["lat", "lon", "totalFlow"]].values.tolist(), radius=16, blur=20, name="Passenger-flow heatmap").add_to(metro_map)
    colors = ["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#56B4E9"]
    layer = folium.FeatureGroup(name="Station clusters")
    for row in data.itertuples():
        folium.CircleMarker([row.lat, row.lon], radius=4 + 7 * np.sqrt(row.totalFlow / data.totalFlow.max()),
                            color=colors[int(row.cluster) % len(colors)], fill=True, fill_opacity=.72,
                            tooltip=f"{row.name} | flow: {int(row.totalFlow):,} | cluster: {row.cluster}").add_to(layer)
    layer.add_to(metro_map); folium.LayerControl().add_to(metro_map); metro_map.save(out / "05_station_flow_map.html")


def run_pipeline(flow_path: Path, stations_path: Path, weather_path: Path | None, calendar_path: Path | None, output_dir: Path, clusters: int = 4) -> dict:
    hourly, station_hour, quality = load_and_aggregate(flow_path)
    hourly = enrich_calendar(hourly, weather_path, calendar_path)
    stations = pd.read_csv(stations_path)
    if stations.columns[0].startswith("Unnamed"):
        stations = stations.drop(columns=stations.columns[0])
    summary = descriptive_tables(hourly, station_hour, stations, output_dir)
    cluster_df, silhouette = cluster_stations(station_hour, output_dir, clusters)
    prediction_df, metrics = predict_flow(hourly, output_dir)
    make_figures(hourly, station_hour, cluster_df, prediction_df, output_dir)
    make_map(stations, station_hour, cluster_df, output_dir)
    report = {"data_quality": quality, "descriptive_summary": summary, "clustering": {"n_clusters": clusters, "silhouette": silhouette}, "prediction": metrics}
    (output_dir / "analysis_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report
