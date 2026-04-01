PRAGMA foreign_keys = ON;

-- Tabela Países --
CREATE TABLE Countries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    country_name TEXT NOT NULL,
    cpi_country REAL,
    cpi_change_country REAL,
    gdp_country REAL,
    g_tertiary_ed_enroll REAL,
    g_primary_ed_enroll REAL,
    life_expectancy REAL,
    country_pop INTEGER,
    country_lat REAL,
    country_long REAL,
    tax_revenue REAL,
    tax_rate REAL
);

-- Tabela Residências --
CREATE TABLE Residences (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    city_of_residence TEXT,
    residence_state TEXT,
    residence_region TEXT,
    country_id INTEGER,
    FOREIGN KEY (country_id) REFERENCES Countries(id)
);

-- Tabela Indústrias --
CREATE TABLE Industry (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    industry_name TEXT NOT NULL UNIQUE
);

-- Tabela Fontes de Riqueza --
CREATE TABLE Source (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_name TEXT NOT NULL UNIQUE
);

-- Tabela Pessoas --
CREATE TABLE People (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    rank INTEGER,
    wealth INTEGER,
    full_name TEXT,
    age INTEGER,
    citizenship TEXT,
    gender TEXT,
    birth_date TEXT,
    title TEXT,
    organization TEXT,
    self_made TEXT,
    status TEXT,

    residence_id INTEGER,
    industry_id INTEGER,

    FOREIGN KEY (residence_id) REFERENCES Residences(id),
    FOREIGN KEY (industry_id) REFERENCES Industry(id)
);

-- Ligação --
CREATE TABLE People_Source (
    people_id INTEGER,
    source_id INTEGER,

    PRIMARY KEY (people_id, source_id),

    FOREIGN KEY (people_id) REFERENCES People(id),
    FOREIGN KEY (source_id) REFERENCES Source(id)
);
