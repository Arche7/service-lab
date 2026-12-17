-- Only 480 minutes per shift after lunch. Include masters with no bookings.
WITH totals AS (
  SELECT m.name AS master, COUNT(b.id) AS jobs,
         COALESCE(SUM(b.finish - b.start), 0) AS minutes
  FROM masters AS m LEFT JOIN bookings AS b ON b.master = m.id
  GROUP BY m.id, m.name
)
SELECT master, jobs, minutes, ROUND(100.0 * minutes / 480, 2) AS load_pct,
       DENSE_RANK() OVER (ORDER BY minutes DESC) AS load_rank
FROM totals ORDER BY load_rank, master;
