-- Star Schema: Dimension Table (Monitoring Nodes & Geospatial Coordinates)
CREATE TABLE IF NOT EXISTS dim_nodes (
    node_id TEXT PRIMARY KEY,
    primary_hub TEXT,
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION
);

-- Star Schema: Fact Table (Daily Operational Logs & Failures)
CREATE TABLE IF NOT EXISTS fact_node_logs (
    id SERIAL PRIMARY KEY,
    log_date DATE,
    region TEXT,
    node_id TEXT,
    hub_id TEXT,
    in_system TEXT,
    local_recording TEXT,
    check_1 TEXT,
    check_2 TEXT,
    check_3 TEXT,
    operator_notes TEXT,
    action_item TEXT,
    status TEXT,
    in_vms TEXT,
    is_failure BOOLEAN,
    failure_category TEXT
);