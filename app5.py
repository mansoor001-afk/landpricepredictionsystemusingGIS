from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

mandal_data = {
    "Vijayawada Urban":  {"base_rate": 12500, "actual": 9800,  "land_type": "Residential"},
    "Ibrahimpatnam":     {"base_rate": 8200,  "actual": 7800,  "land_type": "Residential"},
    "Gannavaram":        {"base_rate": 6900,  "actual": 5200,  "land_type": "Commercial"},
    "Nuzvid":            {"base_rate": 5800,  "actual": 3200,  "land_type": "Agricultural"},
    "Nandigama":         {"base_rate": 4800,  "actual": 4500,  "land_type": "Residential"},
    "Gudivada":          {"base_rate": 4200,  "actual": 4000,  "land_type": "Residential"},
    "Jaggayyapeta":      {"base_rate": 3600,  "actual": 4300,  "land_type": "Industrial"},
    "Avanigadda":        {"base_rate": 2400,  "actual": 2200,  "land_type": "Agricultural"},
    "Tiruvuru":          {"base_rate": 2100,  "actual": 1900,  "land_type": "Agricultural"},
    "Nagayalanka":       {"base_rate": 1800,  "actual": 1700,  "land_type": "Agricultural"},
}

land_type_multipliers = {"Residential": 1.0, "Commercial": 1.3, "Agricultural": 0.6, "Industrial": 1.1}
road_multipliers      = {"NH / State Highway": 1.2, "District Road": 1.0, "Village Road": 0.8, "No Road": 0.6}
water_multipliers     = {"Municipal": 1.1, "Borewell": 1.0, "Canal": 0.95, "No Supply": 0.85}
school_multipliers    = {"Within 1 km": 1.1, "1-3 km": 1.0, "3-5 km": 0.95, "5+ km": 0.85}

anomalies = [
    {"mandal": "Vijayawada Central",      "issue": "Actual 34% below predicted rate",        "severity": "Critical"},
    {"mandal": "Gannavaram Airport Zone", "issue": "Rapid growth — severely undervalued",     "severity": "Critical"},
    {"mandal": "Jaggayyapeta Industrial", "issue": "Rate is 18% above model prediction",      "severity": "Medium"},
    {"mandal": "Tiruvuru Rural Belt",     "issue": "No circle rate update since 2021",        "severity": "Medium"},
]

trend_data = {
    "years":     [2019, 2020, 2021, 2022, 2023, 2024],
    "predicted": [3200, 3800, 4100, 4500, 4700, 4820],
    "actual":    [2900, 3400, 3700, 4000, 4300, 4600],
}

feature_importance = [
    {"feature": "Road Access",      "score": 88},
    {"feature": "City Distance",    "score": 82},
    {"feature": "Land Use Type",    "score": 74},
    {"feature": "School Proximity", "score": 61},
    {"feature": "Water Supply",     "score": 54},
    {"feature": "Satellite NDVI",   "score": 47},
    {"feature": "Historical Sales", "score": 38},
]

def predict_price(mandal, land_type, area, road, distance_km, water, school):
    base  = mandal_data.get(mandal, {}).get("base_rate", 4820)
    price = base
    price *= land_type_multipliers.get(land_type, 1.0)
    price *= road_multipliers.get(road, 1.0)
    price *= water_multipliers.get(water, 1.0)
    price *= school_multipliers.get(school, 1.0)
    if distance_km > 5:
        price *= max(0.7, 1 - (distance_km - 5) * 0.01)
    return round(price), round(price * area)

@app.route("/")
def index():
    table = []
    for i, (name, d) in enumerate(mandal_data.items(), start=1):
        actual    = d["actual"]
        predicted = d["base_rate"]
        variance  = round((predicted - actual) / actual * 100, 1)
        table.append({"no": f"{i:02d}", "mandal": name, "land_type": d["land_type"].upper(),
                       "actual": actual, "predicted": predicted, "variance": variance})
    return render_template("land1.html",
        mandals=list(mandal_data.keys()), table=table,
        anomalies=anomalies, trend=trend_data, features=feature_importance)

@app.route("/predict", methods=["POST"])
def predict():
    d = request.get_json()
    rate, total = predict_price(
        d.get("mandal", "Vijayawada Urban"),
        d.get("land_type", "Residential"),
        float(d.get("area", 200)),
        d.get("road", "NH / State Highway"),
        float(d.get("distance_km", 5)),
        d.get("water", "Municipal"),
        d.get("school", "Within 1 km")
    )
    return jsonify({"rate_per_sqyd": rate, "total_value": total,
                    "area": d.get("area", 200), "mandal": d.get("mandal")})

@app.route("/api/mandals")
def api_mandals():
    return jsonify(list(mandal_data.keys()))

@app.route("/api/table")
def api_table():
    result = []
    for name, d in mandal_data.items():
        actual    = d["actual"]
        predicted = d["base_rate"]
        variance  = round((predicted - actual) / actual * 100, 1)
        result.append({"mandal": name, "land_type": d["land_type"],
                        "actual": actual, "predicted": predicted, "variance": variance})
    return jsonify(result)

if __name__ == "__main__":
    app.run(debug=True)