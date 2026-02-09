CREATE TABLE IF NOT EXISTS teams (
    id SERIAL PRIMARY KEY,
    name VARCHAR(120) UNIQUE NOT NULL,
    country VARCHAR(80)
);

CREATE TABLE IF NOT EXISTS players (
    id SERIAL PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    team_id INTEGER REFERENCES teams(id),
    position VARCHAR(60),
    rating FLOAT
);

CREATE TABLE IF NOT EXISTS matches (
    id SERIAL PRIMARY KEY,
    match_date DATE NOT NULL,
    competition VARCHAR(120),
    season VARCHAR(40),
    home_team_id INTEGER NOT NULL REFERENCES teams(id),
    away_team_id INTEGER NOT NULL REFERENCES teams(id),
    home_score INTEGER,
    away_score INTEGER,
    status VARCHAR(40) DEFAULT 'scheduled',
    CONSTRAINT uq_match UNIQUE (match_date, home_team_id, away_team_id)
);

CREATE TABLE IF NOT EXISTS odds (
    id SERIAL PRIMARY KEY,
    match_id INTEGER NOT NULL REFERENCES matches(id),
    bookmaker VARCHAR(80),
    home_win FLOAT,
    draw FLOAT,
    away_win FLOAT,
    over_2_5 FLOAT,
    under_2_5 FLOAT,
    btts_yes FLOAT,
    btts_no FLOAT
);

CREATE TABLE IF NOT EXISTS injuries (
    id SERIAL PRIMARY KEY,
    player_id INTEGER REFERENCES players(id),
    status VARCHAR(80),
    start_date DATE,
    end_date DATE
);

CREATE TABLE IF NOT EXISTS transfers (
    id SERIAL PRIMARY KEY,
    player_id INTEGER REFERENCES players(id),
    from_team_id INTEGER REFERENCES teams(id),
    to_team_id INTEGER REFERENCES teams(id),
    fee FLOAT,
    transfer_date DATE
);

CREATE TABLE IF NOT EXISTS feature_snapshots (
    id SERIAL PRIMARY KEY,
    match_id INTEGER NOT NULL REFERENCES matches(id),
    feature_key VARCHAR(120) NOT NULL,
    feature_value FLOAT NOT NULL
);

CREATE TABLE IF NOT EXISTS model_registry (
    id SERIAL PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    version VARCHAR(40) NOT NULL,
    metric FLOAT,
    trained_on DATE DEFAULT CURRENT_DATE,
    is_active BOOLEAN DEFAULT FALSE,
    CONSTRAINT uq_model_version UNIQUE (name, version)
);

CREATE TABLE IF NOT EXISTS predictions (
    id SERIAL PRIMARY KEY,
    match_id INTEGER NOT NULL REFERENCES matches(id),
    model_id INTEGER NOT NULL REFERENCES model_registry(id),
    home_win FLOAT,
    draw FLOAT,
    away_win FLOAT,
    over_2_5 FLOAT,
    under_2_5 FLOAT,
    btts_yes FLOAT,
    btts_no FLOAT,
    created_at DATE DEFAULT CURRENT_DATE
);
