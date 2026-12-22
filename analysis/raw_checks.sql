-- What is one row in SUBGRANTEE?
SELECT
    COUNT(*)                          AS total_rows,
    COUNT(DISTINCT uei)               AS distinct_providers,
    COUNT(DISTINCT state || '|' || uei) AS distinct_state_provider,
    COUNT(*) - COUNT(uei)             AS rows_missing_uei
FROM raw.subgrantee;

-- Orphan projects, whose provider isn't in SUBGRANTEE
SELECT p.state, COUNT(*) AS orphan_projects
FROM raw.project AS p
LEFT JOIN raw.subgrantee AS s
       ON s.state = p.state
      AND s.uei   = p.uei
WHERE s.uei IS NULL
GROUP BY p.state
ORDER BY orphan_projects DESC;

-- Orphan locations, whose project isn't in PROJECT
SELECT l.state, COUNT(*) AS orphan_locations
FROM raw.location AS l
LEFT JOIN raw.project AS p
       ON p.state      = l.state
      AND p.project_id = l.project_id
WHERE p.project_id IS NULL
GROUP BY l.state
ORDER BY orphan_locations DESC;

-- Is location_id unique?
SELECT
    COUNT(*)                    AS total_rows,
    COUNT(DISTINCT location_id) AS distinct_locations,
    COUNT(*) - COUNT(DISTINCT location_id) AS duplicate_rows
FROM raw.location;

-- Row counts per table for our six states
SELECT p.state, COUNT(*) AS projects_without_locations
FROM raw.project AS p
LEFT JOIN (SELECT DISTINCT state, project_id FROM raw.location) AS l
       ON l.state      = p.state
      AND l.project_id = p.project_id
WHERE l.project_id IS NULL
  AND p.state IN ('TX','LA','MS','OK','NM','AZ')
GROUP BY p.state
ORDER BY projects_without_locations DESC;


SELECT
    s.state,
    (SELECT COUNT(*) FROM raw.subgrantee AS x WHERE x.state = s.state) AS subgrantees,
    (SELECT COUNT(*) FROM raw.project    AS x WHERE x.state = s.state) AS projects,
    (SELECT COUNT(*) FROM raw.location   AS x WHERE x.state = s.state) AS locations,
    (SELECT COUNT(*) FROM raw.cai        AS x WHERE x.state = s.state) AS cais,
    (SELECT COUNT(*) FROM raw.no_bead    AS x WHERE x.state = s.state) AS no_bead
FROM (VALUES ('TX'), ('LA'), ('MS'), ('OK'), ('NM'), ('AZ')) AS s(state)
ORDER BY locations DESC;