SELECT
  p.civic_event_id,
  p.event_name,
  p.organizer,
  COUNT(ch.attendance_id) AS attendee_count,
  ROUND(SUM(ch.contribution), 2) AS total_total_contribution,
  ROUND(AVG(ch.contribution), 2) AS avg_contribution
FROM civic_event AS p
JOIN attendance AS ch
  ON ch.civic_event_id = p.civic_event_id
GROUP BY
  p.civic_event_id,
  p.event_name,
  p.organizer
ORDER BY total_total_contribution DESC;
