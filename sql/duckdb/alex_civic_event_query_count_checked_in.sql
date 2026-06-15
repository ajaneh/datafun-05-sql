SELECT
    attendee_type,
    (COUNT(*) - SUM(checked_in)) AS Absence_Count,
    -- Directly sum the column since adding 1s and 0s equals the count of 1s
    SUM(checked_in) AS Attended
FROM attendance
GROUP BY attendee_type;
