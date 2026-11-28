-- Exports for python: save each grid as csv in the project root.
-- banks_growth_panel.csv comes from 06.
USE svb_project;
GO

-- banks_before_after_svb.csv
SELECT * FROM v_cross_section;

-- deposits_by_group.csv
SELECT * FROM v_event_quartiles;
