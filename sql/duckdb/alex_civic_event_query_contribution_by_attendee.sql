SELECT
  attendee_type,
  COUNT(*) AS attendance_count,
  ROUND(SUM(contribution), 2) AS total_contribution,
  ROUND(AVG(contribution), 2) AS avg_contribution
FROM attendance
WHERE checked_in = 1
GROUP BY attendee_type
ORDER BY total_contribution DESC;
