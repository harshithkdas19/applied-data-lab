WITH hourly AS (
  SELECT workingday, hr, COUNT(*) AS observations, SUM(cnt) AS rides,
         AVG(cnt) AS mean_rides, AVG(casual) AS casual_mean,
         AVG(registered) AS member_mean
  FROM trips WHERE mnth BETWEEN ? AND ? AND yr BETWEEN ? AND ?
  GROUP BY workingday, hr
)
SELECT *, RANK() OVER (PARTITION BY workingday ORDER BY mean_rides DESC) AS peak_rank,
       100.0 * rides / SUM(rides) OVER (PARTITION BY workingday) AS share_pct
FROM hourly ORDER BY workingday, hr
