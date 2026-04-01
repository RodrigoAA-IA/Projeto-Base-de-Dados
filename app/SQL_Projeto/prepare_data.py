import pandas as pd
import numpy as np

TSV_FILE = "Billionaires.tsv"

def clean(x):
    if pd.isna(x):
        return None
    x = str(x).strip()
    return x if x else None

def clean_numeric(x):
    if pd.isna(x):
        return None
    x = str(x).replace(",", "").replace("$", "").replace("%", "").strip()
    return x if x else None

# ==========================================
# LER TSV + NORMALIZAR NOMES DE COLUNAS
# ==========================================

df = pd.read_csv(TSV_FILE, sep="\t", dtype=str, encoding="utf-8")

# Normalizar nomes 
df.columns = df.columns.str.strip().str.lower()

print("\n✔ Colunas carregadas do TSV:")
print(df.columns.tolist())

# Validar presença de industries
if "industries" not in df.columns:
    raise ValueError("❌ ERRO: a coluna 'industries' NÃO existe no TSV após normalização!")

print("\n✔ Dataset carregado:", df.shape)

# ==========================================
# TABELA COUNTRIES
# ==========================================

countries = df[[
    "country",
    "cpi_country",
    "cpi_change_country",
    "gdp_country",
    "gross_tertiary_education_enrollment",
    "gross_primary_education_enrollment_country",
    "life_expectancy_country",
    "population_country",
    "latitude_country",
    "longitude_country",
    "tax_revenue_country_country",
    "total_tax_rate_country"
]].drop_duplicates().reset_index(drop=True)

countries.columns = [
    "country_name",
    "cpi_country",
    "cpi_change_country",
    "gdp_country",
    "g_tertiary_ed_enroll",
    "g_primary_ed_enroll",
    "life_expectancy",
    "country_pop",
    "country_lat",
    "country_long",
    "tax_revenue",
    "tax_rate"
]

for col in countries.columns:
    if col != "country_name":
        countries[col] = countries[col].apply(clean_numeric)

countries["id"] = countries.index + 1
countries = countries[[
    "id", "country_name", "cpi_country", "cpi_change_country",
    "gdp_country", "g_tertiary_ed_enroll", "g_primary_ed_enroll",
    "life_expectancy", "country_pop", "country_lat", "country_long",
    "tax_revenue", "tax_rate"
]]

countries.to_csv("countries.csv", index=False)
print("✔ countries.csv gerado:", len(countries), "países")

country_map = dict(zip(countries["country_name"], countries["id"]))

# ==========================================
# TABELA RESIDENCES
# ==========================================

res = df[["city", "state", "residencestateregion", "country"]].drop_duplicates().reset_index(drop=True)
res.columns = ["city_of_residence", "residence_state", "residence_region", "country_name"]

res["country_id"] = res["country_name"].map(country_map)
res["id"] = res.index + 1

res = res[["id", "city_of_residence", "residence_state", "residence_region", "country_id"]]
res.to_csv("residences.csv", index=False)
print("✔ residences.csv gerado:", len(res), "residências")

# Map para residence_id
res_map = {
    (clean(r.city_of_residence), clean(r.residence_state), clean(r.residence_region), r.country_id): r.id
    for r in res.itertuples()
}

# ==========================================
# TABELA INDUSTRY 
# ==========================================

industry_df = (
    df["category"]
    .dropna()
    .drop_duplicates()
    .sort_values()
    .reset_index(drop=True)
)

industry_df = industry_df.to_frame(name="industry_name")
industry_df["id"] = industry_df.index + 1
industry_df = industry_df[["id", "industry_name"]]
industry_df.to_csv("industry.csv", index=False)

print("✔ industry.csv gerado:", len(industry_df), "categorias")

industry_map = dict(zip(industry_df["industry_name"], industry_df["id"]))


# ==========================================
# TABELA SOURCE (MULTIVALOR)
# ==========================================

source_set = set()

for x in df["source"].dropna():
    parts = [p.strip() for p in x.split(",")]
    for p in parts:
        if p:
            source_set.add(p)

source_df = pd.DataFrame(sorted(source_set), columns=["source_name"])
source_df["id"] = source_df.index + 1
source_df = source_df[["id", "source_name"]]
source_df.to_csv("source.csv", index=False)

print("✔ source.csv gerado:", len(source_df), "sources")

source_map = dict(zip(source_df["source_name"], source_df["id"]))

# ==========================================
# TABELA PEOPLE
# ==========================================

people = pd.DataFrame({
    "id": df.index + 1,
    "rank": df["rank"].apply(clean_numeric),
    "wealth": df["finalworth"].apply(clean_numeric),
    "full_name": df["personname"],
    "age": df["age"].apply(clean_numeric),
    "citizenship": df["countryofcitizenship"],
    "gender": df["gender"],
    "birth_date": df["birthdate"],
    "title": df["title"],
    "organization": df["organization"],
    "self_made": df["selfmade"],
    "status": df["status"],
})

# residence_id
res_ids = []
for row in df.itertuples():
    key = (
        clean(row.city),
        clean(row.state),
        clean(row.residencestateregion),
        country_map.get(clean(row.country))
    )
    res_ids.append(res_map.get(key))

people["residence_id"] = res_ids

# industry_id (single industry via category)
people["industry_id"] = df["category"].map(industry_map)

people.to_csv("people.csv", index=False)
print("✔ people.csv gerado:", len(people), "registos")

# ==========================================
# TABELA PEOPLE_SOURCE (multivalor)
# ==========================================

rows = []

for i, row in df.iterrows():
    person_id = i + 1
    if pd.isna(row["source"]):
        continue

    parts = [p.strip() for p in row["source"].split(",")]
    for p in parts:
        if p in source_map:
            rows.append([person_id, source_map[p]])

people_source = pd.DataFrame(rows, columns=["people_id", "source_id"])
people_source.to_csv("people_source.csv", index=False)

print("✔ people_source.csv gerado:", len(people_source), "ligações pessoa–fonte")

print("\n🎉 TODOS OS CSV FORAM GERADOS COM SUCESSO!")
