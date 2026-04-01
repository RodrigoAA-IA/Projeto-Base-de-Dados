import warnings
warnings.filterwarnings("ignore", category=FutureWarning)

from flask import render_template, Flask, request  
import db

# ============================================================
# CORES DOS CARTÕES → ASSOCIADAS A CADA QUERY
# ============================================================
QUERY_GRADIENTS = {
    1: "gradient-gold",
    2: "gradient-blue",
    3: "gradient-green",
    4: "gradient-purple",
    5: "gradient-cyan",
    6: "gradient-pink",
    7: "gradient-orange",
    8: "gradient-dark",
    9: "gradient-aqua",
    10: "gradient-royal",
    11: "gradient-tech",
    12: "gradient-red",
}

APP = Flask(__name__)

# ============================================================
# FUNÇÃO AUXILIAR PARA RENDERIZAR QUERIES
# ============================================================
def render_query(qid, title, rows):
    gradient = QUERY_GRADIENTS.get(qid, "gradient-gold")
    return render_template("query.html",
                           title=title,
                           rows=rows,
                           gradient=gradient)

# ============================================================
# HOME
# ============================================================
@APP.route('/')
def index():
    return render_template("index.html")

# ============================================================
# PEOPLE (LIST + DETAIL)
# ============================================================
@APP.route('/people/')
def people_list():
    db.connect()
    
    search_query = request.args.get('q')
    
    # Início da Query
    sql = """
        SELECT 
            P.id, 
            P.rank, 
            P.full_name, 
            P.wealth,
            P.age,
            I.industry_name,
            I.id AS industry_true_id,
            R.city_of_residence,
            R.id AS residence_true_id,
            C.country_name AS residence_country,
            C.id AS country_true_id
        FROM People P
        LEFT JOIN Industry I ON P.industry_id = I.id
        LEFT JOIN Residences R ON P.residence_id = R.id
        LEFT JOIN Countries C ON R.country_id = C.id
    """
    
    # 2. SE houver pesquisa, adicionamos o filtro WHERE
    query_params = []
    if search_query:
        sql += " WHERE P.full_name LIKE ? "
        # O % serve para encontrar texto no meio (ex: "Elon" encontra "Elon Musk")
        query_params.append('%' + search_query + '%')
    
    # 3. Finalizamos a query com a ordenação
    sql += " ORDER BY CAST(P.rank AS INTEGER) "

    rows = db.execute(sql, query_params).fetchall()
    
    people_data = []
    for row in rows:
        person = dict(row)
        sources = db.execute("""
            SELECT S.id, S.source_name 
            FROM People_Source PS
            JOIN Source S ON PS.source_id = S.id
            WHERE PS.people_id = ?
        """, [person['id']]).fetchall()
        person['sources'] = sources
        people_data.append(person)

    db.close()
    
    return render_template(
        "people_list.html",
        title="Pessoas",
        search_query=search_query, 
        list_items=[
            "Visualização de múltiplas fontes por pessoa",
            "Navegação direta para cada empresa/fonte",
            "Integração total da base de dados"
        ],
        people=people_data 
    )

@APP.route('/people/<int:pid>/')
def people_detail(pid):
    db.connect() 

    sql = """
        SELECT 
            P.*,
            I.industry_name,
            R.city_of_residence, R.residence_state, R.residence_region,
            C.country_name AS residence_country
        FROM People P
        LEFT JOIN Industry I ON P.industry_id = I.id
        LEFT JOIN Residences R ON P.residence_id = R.id
        LEFT JOIN Countries C ON R.country_id = C.id
        WHERE P.id = ?
    """

    person = db.execute(sql, [pid]).fetchone()
    
    if person is None:
        db.close() 
        return f"Pessoa com ID {pid} não encontrada", 404

    sources = db.execute("""
        SELECT S.source_name, S.id 
        FROM People_Source PS
        JOIN Source S ON S.id = PS.source_id
        WHERE PS.people_id = ?
        ORDER BY S.source_name
    """, [pid]).fetchall()

    db.close() 
    
    return render_template("people_detail.html",
                           person=person,
                           sources=sources)

# ============================================================
# INDUSTRY (LIST + DETAIL)
# ============================================================
@APP.route('/industry/')
def industry_list():
    db.connect()
    
    search_query = request.args.get('q')
    
    sql = "SELECT id, industry_name FROM Industry "
    params = []

    if search_query:
        sql += " WHERE industry_name LIKE ? "
        params.append('%' + search_query + '%')
    
    sql += " ORDER BY industry_name"

    rows = db.execute(sql, params).fetchall()
    db.close()

    return render_template("industry_list.html", industries=rows, search_query=search_query)


@APP.route('/industry/<int:iid>/')
def industry_detail(iid):
    db.connect() 

    industry = db.execute("SELECT * FROM Industry WHERE id = ?", [iid]).fetchone()

    if industry is None:
        db.close() 
        return f"Indústria com ID {iid} não encontrada", 404

    people = db.execute("""
        SELECT id, full_name, wealth, age
        FROM People
        WHERE industry_id = ?
        ORDER BY CAST(wealth AS INTEGER) DESC
    """, [iid]).fetchall()

    db.close() 
    return render_template("industry_detail.html",
                           industry=industry,
                           people=people)

# ============================================================
# SOURCES (LIST + DETAIL)
# ============================================================
@APP.route('/sources/')
def sources_list():
    db.connect()

    search_query = request.args.get('q')
    
    sql = "SELECT id, source_name FROM Source "
    params = []

    if search_query:
        sql += " WHERE source_name LIKE ? "
        params.append('%' + search_query + '%')

    sql += " ORDER BY source_name"

    rows = db.execute(sql, params).fetchall()
    db.close()

    return render_template("sources_list.html", sources=rows, search_query=search_query)


@APP.route('/sources/<int:sid>/')
def sources_detail(sid):
    db.connect() 

    source = db.execute("SELECT * FROM Source WHERE id = ?", [sid]).fetchone()

    if source is None:
        db.close() 
        return f"Fonte com ID {sid} não encontrada", 404

    people = db.execute("""
        SELECT P.id, P.full_name, P.wealth
        FROM People_Source PS
        JOIN People P ON P.id = PS.people_id
        WHERE PS.source_id = ?
        ORDER BY CAST(P.wealth AS INTEGER) DESC
    """, [sid]).fetchall()

    db.close() 
    return render_template("sources_detail.html",
                           source=source,
                           people=people)

# ============================================================
# COUNTRIES (LIST + DETAIL)
# ============================================================
@APP.route('/countries/')
def countries_list():
    db.connect()

    search_query = request.args.get('q')

    sql = "SELECT id, country_name, country_pop FROM Countries "
    params = []

    if search_query:
        sql += " WHERE country_name LIKE ? "
        params.append('%' + search_query + '%')

    sql += " ORDER BY country_name"

    rows = db.execute(sql, params).fetchall()
    db.close()

    return render_template("countries_list.html", countries=rows, search_query=search_query)

@APP.route('/countries/<int:cid>/')
def country_detail(cid):
    db.connect() 

    row = db.execute("SELECT * FROM Countries WHERE id = ?", [cid]).fetchone()

    db.close() 

    if row is None:
        return f"País com ID {cid} não encontrado", 404

    return render_template("country_detail.html", country=row)

# ============================================================
# RESIDENCES (LIST + DETAIL)
# ============================================================
@APP.route('/residences/')
def residences_list():
    db.connect()

    search_query = request.args.get('q')

    # Query atualizada para ir buscar o ID do país (C.id)
    sql = """
        SELECT 
            R.*, 
            C.country_name,
            C.id AS country_true_id
        FROM Residences R
        LEFT JOIN Countries C ON R.country_id = C.id
    """
    params = []

    if search_query:
        # Pesquisa inteligente: procura na Cidade OU no País
        sql += " WHERE R.city_of_residence LIKE ? OR C.country_name LIKE ? "
        params.append('%' + search_query + '%')
        params.append('%' + search_query + '%')

    sql += " ORDER BY C.country_name, R.city_of_residence"

    rows = db.execute(sql, params).fetchall()
    db.close()

    return render_template("residences_list.html", residences=rows, search_query=search_query)

@APP.route('/residences/<int:rid>/')
def residence_detail(rid):
    db.connect() 

    row = db.execute("""
        SELECT R.*, C.country_name
        FROM Residences R
        LEFT JOIN Countries C ON R.country_id = C.id
        WHERE R.id = ?
    """, [rid]).fetchone()

    db.close() 

    if row is None:
        return f"Residência com ID {rid} não encontrada", 404

    return render_template("residence_detail.html", residence=row)

# ============================================================
# PÁGINA SOBRE / RELATÓRIO
# ============================================================
@APP.route('/about/')
def about():
    return render_template("about.html")

# ============================================================
# QUERIES MENU
# ============================================================
@APP.route('/queries/')
def queries_menu():

    query_list = [
        ("Top 10 Bilionários", "/query1/"),
        ("Nº de Bilionários por País", "/query2/"),
        ("Média de Riqueza por País", "/query3/"),
        ("Bilionários +80 anos", "/query4/"),
        ("PIB vs Nº Bilionários", "/query5/"),
        ("Mulheres mais ricas", "/query6/"),
        ("Self-Made vs Não", "/query7/"),
        ("Bilionários por Indústria", "/query8/"),
        ("Expectativa de Vida", "/query9/"),
        ("Mais Rico por País", "/query10/"),
        ("Distribuição Etária", "/query11/"),
        ("Top Fontes de Riqueza", "/query12/"),
    ]

    return render_template("queries.html", queries=query_list)


# ============================================================
# QUERIES INDIVIDUAIS (1 → 12)
# ============================================================

@APP.route('/query1/')
def query1():
    db.connect() 
    
    rows = db.execute("""
        SELECT id, full_name, wealth, citizenship
        FROM People
        ORDER BY CAST(wealth AS INTEGER) DESC
        LIMIT 10;
    """).fetchall()
    
    db.close() 
    
    return render_query(1, "Top 10 Bilionários", rows)

@APP.route('/query2/')
def query2():
    db.connect()

    rows = db.execute("""
        SELECT citizenship AS country, COUNT(*) AS total
        FROM People
        GROUP BY citizenship
        ORDER BY total DESC;
    """).fetchall()

    db.close()

    return render_query(2, "Bilionários por Nacionalidade", rows)

@APP.route('/query3/')
def query3():
    db.connect()

    rows = db.execute("""
        SELECT citizenship, AVG(CAST(wealth AS INTEGER)) AS avg_wealth
        FROM People
        GROUP BY citizenship
        ORDER BY avg_wealth DESC;
    """).fetchall()

    db.close()

    return render_query(3, "Média de Riqueza por País", rows)

@APP.route('/query4/')
def query4():
    db.connect()

    rows = db.execute("""
        SELECT id, full_name, age, wealth
        FROM People
        WHERE CAST(age AS INTEGER) > 80
        ORDER BY CAST(wealth AS INTEGER) DESC;
    """).fetchall()

    db.close()

    return render_query(4, "+80 anos", rows)

@APP.route('/query5/')
def query5():
    db.connect()

    rows = db.execute("""
        SELECT C.country_name, C.gdp_country, COUNT(P.id) AS total
        FROM Countries C
        LEFT JOIN Residences R ON R.country_id = C.id
        LEFT JOIN People P ON P.residence_id = R.id
        GROUP BY C.id
        ORDER BY CAST(C.gdp_country AS INTEGER) DESC;
    """).fetchall()

    db.close()

    return render_query(5, "PIB vs Nº Bilionários", rows)

@APP.route('/query6/')
def query6():
    db.connect()

    rows = db.execute("""
        SELECT full_name, wealth, citizenship
        FROM People
        WHERE gender = 'F'
        ORDER BY CAST(wealth AS INTEGER) DESC;
    """).fetchall()

    db.close()

    return render_query(6, "Mulheres Mais Ricas", rows)

@APP.route('/query7/')
def query7():
    db.connect()

    rows = db.execute("""
        SELECT self_made, COUNT(*) AS total
        FROM People
        GROUP BY self_made;
    """).fetchall()

    db.close()

    return render_query(7, "Self-Made vs Não", rows)

@APP.route('/query8/')
def query8():
    db.connect()

    rows = db.execute("""
        SELECT P.full_name, I.industry_name
        FROM People P
        LEFT JOIN Industry I ON I.id = P.industry_id
        ORDER BY P.full_name;
    """).fetchall()

    db.close()

    return render_query(8, "Bilionários por Indústria", rows)

@APP.route('/query9/')
def query9():
    db.connect()

    rows = db.execute("""
        SELECT country_name, life_expectancy
        FROM Countries
        ORDER BY CAST(life_expectancy AS INTEGER) DESC
        LIMIT 15;
    """).fetchall()

    db.close()

    return render_query(9, "Expectativa de Vida", rows)

@APP.route('/query10/')
def query10():
    db.connect()

    rows = db.execute("""
        SELECT citizenship, full_name,
               MAX(CAST(wealth AS INTEGER)) AS max_wealth
        FROM People
        GROUP BY citizenship
        ORDER BY max_wealth DESC;
    """).fetchall()

    db.close()

    return render_query(10, "Mais Rico por País", rows)

@APP.route('/query11/')
def query11():
    db.connect()

    rows = db.execute("""
        SELECT 
            CASE 
                WHEN CAST(age AS INTEGER) < 40 THEN 'Menos de 40'
                WHEN CAST(age AS INTEGER) BETWEEN 40 AND 60 THEN '40–60'
                WHEN CAST(age AS INTEGER) BETWEEN 60 AND 80 THEN '60–80'
                ELSE 'Mais de 80'
            END AS faixa_etaria,
            COUNT(*) AS total
        FROM People
        GROUP BY faixa_etaria;
    """).fetchall()

    db.close()

    return render_query(11, "Distribuição Etária", rows)

@APP.route('/query12/')
def query12():
    db.connect()

    rows = db.execute("""
        SELECT S.source_name, COUNT(PS.people_id) AS total
        FROM Source S
        JOIN People_Source PS ON S.id = PS.source_id
        GROUP BY S.id
        ORDER BY total DESC
        LIMIT 10;
    """).fetchall()

    db.close()

    return render_query(12, "Top Fontes de Riqueza", rows)

