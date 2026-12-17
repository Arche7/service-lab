-- Each conflicting pair appears once. Jobs that share just one endpoint are valid.
SELECT a.master, a.id, b.id
FROM bookings a JOIN bookings b
 ON a.master = b.master AND a.id < b.id
AND a.start < b.finish AND b.start < a.finish
ORDER BY a.master, a.id, b.id;
