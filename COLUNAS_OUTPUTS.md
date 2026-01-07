# 📋 Mapeamento de Colunas dos Outputs

## airline_cluster_assignments.csv
```
AIRLINE, cluster
```

## airline_features.csv
```
AIRLINE, avg_departure_delay, std_departure_delay, median_departure_delay,
avg_arrival_delay, std_arrival_delay, median_arrival_delay,
WEATHER_DELAY_<lambda>, AIRLINE_DELAY_<lambda>, AIR_SYSTEM_DELAY_<lambda>,
LATE_AIRCRAFT_DELAY_<lambda>, total_cancelled, cancellation_rate,
total_diverted, avg_distance, total_distance, total_flights,
num_origin_airports, num_dest_airports, on_time_rate, delay_variability,
network_size, avg_flight_distance, AIRLINE, cluster
```

## cluster_profiles_detailed.csv ⭐
```
cluster, avg_departure_delay, avg_arrival_delay, on_time_rate,
cancellation_rate, total_flights, avg_distance, network_size, num_airlines
```

## airport_clusters.csv
```
(index), avg_departure_delay, std_departure_delay, median_departure_delay,
avg_arrival_delay, std_arrival_delay, cancellation_rate_origin,
cancellation_rate_dest, diversion_rate, avg_distance, num_airlines,
origin_volume, dest_volume, total_volume, delay_variability,
operational_efficiency, cluster
```

## route_clusters.csv
```
ROUTE, avg_departure_delay, std_departure_delay, avg_arrival_delay,
std_arrival_delay, cancellation_rate, avg_distance, num_airlines,
num_flights, delay_consistency, on_time_rate, competition_level, cluster
```

## flight_anomalies.csv
```
YEAR, MONTH, DAY, DAY_OF_WEEK, AIRLINE, FLIGHT_NUMBER, TAIL_NUMBER,
ORIGIN_AIRPORT, DESTINATION_AIRPORT, SCHEDULED_DEPARTURE, DEPARTURE_TIME,
DEPARTURE_DELAY, TAXI_OUT, WHEELS_OFF, SCHEDULED_TIME, ELAPSED_TIME,
AIR_TIME, DISTANCE, WHEELS_ON, TAXI_IN, SCHEDULED_ARRIVAL, ARRIVAL_TIME,
ARRIVAL_DELAY, DIVERTED, CANCELLED, CANCELLATION_REASON, AIR_SYSTEM_DELAY,
SECURITY_DELAY, AIRLINE_DELAY, LATE_AIRCRAFT_DELAY, WEATHER_DELAY, DATE,
anomaly_iso, anomaly_lof, anomaly_consensus
```

## hourly_analysis.csv
```
SCHEDULED_HOUR, avg_delay, std_delay, median_delay, avg_arrival_delay,
cancellation_rate, num_flights
```

## monthly_analysis.csv
```
MONTH, avg_delay, std_delay, avg_arrival_delay, cancellation_rate, num_flights
```

## seasonal_analysis.csv
```
SEASON, DEPARTURE_DELAY_mean, DEPARTURE_DELAY_std, ARRIVAL_DELAY_mean,
CANCELLED_mean, WEATHER_DELAY_<lambda>, AIRLINE_count
```

---

## ✅ Colunas Corretas para Dashboard

### Airlines (cluster_profiles_detailed.csv)
- ✅ `cluster`
- ✅ `num_airlines`
- ✅ `total_flights`
- ✅ `on_time_rate`
- ✅ `avg_departure_delay`
- ✅ `cancellation_rate`
- ✅ `avg_distance`
- ✅ `network_size`

### Airports (airport_clusters.csv)
- ✅ `cluster`
- ✅ `total_volume`
- ✅ `avg_departure_delay`
- ✅ `cancellation_rate_origin`
- ✅ `num_airlines`
- ✅ `operational_efficiency`

### Routes (route_clusters.csv)
- ✅ `cluster`
- ✅ `num_flights`
- ✅ `avg_departure_delay`
- ✅ `avg_distance`
- ✅ `on_time_rate`
- ✅ `competition_level`

### Anomalies (flight_anomalies.csv)
- ✅ `anomaly_iso`
- ✅ `anomaly_lof`
- ✅ `anomaly_consensus`
- ✅ `DEPARTURE_DELAY`
- ✅ `ARRIVAL_DELAY`
- ✅ `DISTANCE`

### Temporal (hourly_analysis.csv, seasonal_analysis.csv)
- ✅ Hourly: `SCHEDULED_HOUR`, `avg_delay`, `num_flights`
- ✅ Seasonal: `SEASON`, `DEPARTURE_DELAY_mean`, `AIRLINE_count`
