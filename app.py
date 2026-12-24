from flask import Flask, render_template_string, request

app = Flask(__name__)

# Fictional demonstration records. These are not live or real satellite data.
SAMPLE_OBJECTS = [
    ("DEMO-001", "Sample Alpha", 421, 51.6, "LEO", "Demo Operator A"),
    ("DEMO-002", "Sample Bravo", 438, 53.0, "LEO", "Demo Operator B"),
    ("DEMO-003", "Sample Charlie", 455, 97.4, "LEO", "Demo Operator A"),
    ("DEMO-004", "Sample Delta", 472, 53.2, "LEO", "Demo Operator C"),
    ("DEMO-005", "Sample Echo", 489, 97.6, "LEO", "Demo Operator B"),
    ("DEMO-006", "Sample Foxtrot", 512, 53.1, "LEO", "Demo Operator A"),
    ("DEMO-007", "Sample Golf", 526, 97.5, "LEO", "Demo Operator C"),
    ("DEMO-008", "Sample Hotel", 548, 53.0, "LEO", "Demo Operator B"),
    ("DEMO-009", "Sample India", 563, 97.3, "LEO", "Demo Operator A"),
    ("DEMO-010", "Sample Juliet", 581, 53.4, "LEO", "Demo Operator C"),
    ("DEMO-011", "Sample Kilo", 604, 97.7, "LEO", "Demo Operator B"),
    ("DEMO-012", "Sample Lima", 631, 53.2, "LEO", "Demo Operator A"),
    ("DEMO-013", "Sample Mike", 676, 97.8, "LEO", "Demo Operator C"),
    ("DEMO-014", "Sample November", 728, 98.1, "LEO", "Demo Operator B"),
    ("DEMO-015", "Sample Oscar", 811, 98.4, "LEO", "Demo Operator A"),
    ("DEMO-016", "Sample Papa", 925, 99.0, "LEO", "Demo Operator C"),
    ("DEMO-017", "Sample Quebec", 1210, 65.0, "LEO", "Demo Operator B"),
    ("DEMO-018", "Sample Romeo", 1840, 64.8, "LEO", "Demo Operator A"),
    ("DEMO-019", "Sample Sierra", 6200, 55.0, "MEO", "Demo Operator C"),
    ("DEMO-020", "Sample Tango", 10800, 55.2, "MEO", "Demo Operator B"),
    ("DEMO-021", "Sample Uniform", 20200, 56.0, "MEO", "Demo Operator A"),
    ("DEMO-022", "Sample Victor", 23500, 56.4, "MEO", "Demo Operator C"),
    ("DEMO-023", "Sample Whiskey", 35786, 0.1, "GEO", "Demo Operator B"),
    ("DEMO-024", "Sample X-ray", 35786, 0.2, "GEO", "Demo Operator A"),
    ("DEMO-025", "Sample Yankee", 35786, 0.0, "GEO", "Demo Operator C"),
    ("DEMO-026", "Sample Zulu", 35786, 0.1, "GEO", "Demo Operator B"),
]

# Example altitude bands for grouping the demonstration records.
BANDS = [
    ("300-399 km", 300, 399),
    ("400-499 km", 400, 499),
    ("500-599 km", 500, 599),
    ("600-699 km", 600, 699),
    ("700-999 km", 700, 999),
    ("1,000-1,999 km", 1000, 1999),
    ("2,000-9,999 km", 2000, 9999),
    ("10,000-19,999 km", 10000, 19999),
    ("20,000-34,999 km", 20000, 34999),
    ("35,000-35,999 km", 35000, 35999),
    ("36,000+ km", 36000, 100000),
]


def get_band(altitude_km):
    for label, lower, upper in BANDS:
        if lower <= altitude_km <= upper:
            return label
    return "Outside configured bands"


def get_status(count):
    # Simple demo thresholds, not official risk or safety classifications.
    if count >= 5:
        return "High"
    if count >= 3:
        return "Moderate"
    return "Low"


def build_objects():
    objects = []
    for sat_id, name, altitude, inclination, orbit_type, operator in SAMPLE_OBJECTS:
        objects.append({
            "sat_id": sat_id,
            "name": name,
            "altitude": altitude,
            "inclination": inclination,
            "orbit_type": orbit_type,
            "operator": operator,
            "band": get_band(altitude),
        })
    return objects


@app.route("/")
def index():
    objects = build_objects()
    selected_band = request.args.get("band", "all")

    band_rows = []
    for label, _lower, _upper in BANDS:
        count = sum(1 for obj in objects if obj["band"] == label)
        band_rows.append({
            "label": label,
            "count": count,
            "status": get_status(count),
        })

    busiest_band = max(band_rows, key=lambda row: row["count"])
    highest_count = max((row["count"] for row in band_rows), default=1) or 1

    if selected_band == "all":
        visible_objects = objects
    else:
        visible_objects = [obj for obj in objects if obj["band"] == selected_band]

    return render_template_string(
        PAGE,
        objects=visible_objects,
        band_rows=band_rows,
        selected_band=selected_band,
        busiest_band=busiest_band,
        total_objects=len(objects),
        highest_count=highest_count,
        bands=BANDS,
    )


PAGE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Orbit Crowding Monitor</title>
  <style>
    :root {
      color-scheme: dark;
      --background: #0b1020;
      --panel: #141c30;
      --panel-light: #1b2740;
      --text: #edf3ff;
      --muted: #a7b4cc;
      --accent: #62d6c5;
      --border: #2b3955;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      background: radial-gradient(ellipse at top left, #172747, var(--background) 55%);
      color: var(--text);
      font: 15px/1.5 system-ui, -apple-system, Segoe UI, sans-serif;
    }
    main { max-width: 1120px; margin: 0 auto; padding: 32px 20px 56px; }
    h1 { margin: 0; font-size: clamp(28px, 5vw, 42px); letter-spacing: -1px; }
    h2 { margin: 0 0 18px; font-size: 20px; }
    p { color: var(--muted); }
    .subtitle { margin: 8px 0 22px; }
    .notice {
      padding: 13px 16px; margin: 18px 0 22px;
      border: 1px solid #826b36; border-radius: 12px;
      background: #302918; color: #ffe6a6;
    }
    .grid { display: grid; gap: 16px; }
    .cards { grid-template-columns: repeat(4, minmax(0, 1fr)); margin: 20px 0; }
    .panel, .card {
      background: linear-gradient(145deg, var(--panel-light), var(--panel));
      border: 1px solid var(--border); border-radius: 16px;
      box-shadow: 0 10px 28px #0002;
    }
    .card { padding: 18px; }
    .card-label { color: var(--muted); font-size: 13px; }
    .card-value { display: block; margin-top: 5px; font-size: 25px; font-weight: 750; }
    .panel { padding: 20px; margin-top: 18px; }
    .two-col { grid-template-columns: 1.1fr 0.9fr; }
    .bar-row { display: grid; grid-template-columns: 150px 1fr 42px; gap: 12px; align-items: center; margin: 12px 0; }
    .bar-label { color: var(--muted); font-size: 13px; }
    .track { height: 12px; background: #0b1223; border-radius: 20px; overflow: hidden; }
    .bar { height: 100%; border-radius: 20px; background: linear-gradient(90deg, #44b8d1, var(--accent)); }
    .count { text-align: right; font-weight: 700; }
    .badge { display: inline-block; padding: 3px 9px; border-radius: 999px; font-size: 12px; }
    .High { color: #ffd4d4; background: #702e3a; }
    .Moderate { color: #ffe5ad; background: #695021; }
    .Low { color: #c5f7dc; background: #20533c; }
    form { display: flex; align-items: end; gap: 10px; flex-wrap: wrap; margin-bottom: 16px; }
    label { display: grid; gap: 6px; color: var(--muted); font-size: 13px; }
    select, input, button {
      color: var(--text); background: #0d1528; border: 1px solid var(--border);
      border-radius: 9px; padding: 10px 12px; font: inherit;
    }
    button { cursor: pointer; background: #173b4a; border-color: #276477; }
    button:hover { background: #205368; }
    input { min-width: 210px; }
    .table-wrap { overflow-x: auto; }
    table { border-collapse: collapse; width: 100%; min-width: 700px; }
    th, td { text-align: left; padding: 11px 10px; border-bottom: 1px solid var(--border); }
    th { color: var(--muted); font-size: 12px; text-transform: uppercase; letter-spacing: .05em; }
    td { font-size: 14px; }
    .small-note { font-size: 12px; color: var(--muted); }
    .empty { padding: 20px 0; color: var(--muted); }
    @media (max-width: 850px) {
      .cards { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      .two-col { grid-template-columns: 1fr; }
    }
    @media (max-width: 480px) {
      main { padding: 24px 14px 40px; }
      .cards { grid-template-columns: 1fr 1fr; gap: 10px; }
      .card { padding: 14px; }
      .card-value { font-size: 21px; }
      .bar-row { grid-template-columns: 118px 1fr 28px; gap: 8px; }
    }
  </style>
</head>
<body>
<main>
  <h1>Orbit Crowding Monitor</h1>
  <p class="subtitle">A simple dashboard for exploring object counts across orbital altitude bands.</p>

  <div class="notice">
    Demo only: all records are fictional sample data. Counts and status labels are illustrative;
    this app does not use live satellite catalogs or calculate conjunction or collision risk.
  </div>

  <section class="grid cards">
    <div class="card">
      <span class="card-label">Objects in demo dataset</span>
      <strong class="card-value">{{ total_objects }}</strong>
    </div>
    <div class="card">
      <span class="card-label">Altitude bands shown</span>
      <strong class="card-value">{{ band_rows|length }}</strong>
    </div>
    <div class="card">
      <span class="card-label">Busiest sample band</span>
      <strong class="card-value">{{ busiest_band.label }}</strong>
    </div>
    <div class="card">
      <span class="card-label">Objects in busiest band</span>
      <strong class="card-value">{{ busiest_band.count }}</strong>
    </div>
  </section>

  <section class="grid two-col">
    <div class="panel">
      <h2>Objects by altitude band</h2>
      <p class="small-note">Bars show counts in this sample dataset, not real-world orbit density.</p>
      {% for row in band_rows %}
        <div class="bar-row">
          <span class="bar-label">{{ row.label }}</span>
          <div class="track">
            <div class="bar" style="width: {{ (row.count / highest_count * 100)|round }}%"></div>
          </div>
          <span class="count">{{ row.count }}</span>
        </div>
      {% endfor %}
    </div>

    <div class="panel">
      <h2>Sample crowding indicators</h2>
      <p class="small-note">These labels use simple demo count thresholds only.</p>
      {% for row in band_rows %}
        {% if row.count > 0 %}
          <p>
            <strong>{{ row.label }}</strong> —
            {{ row.count }} sample objects
            <span class="badge {{ row.status }}">{{ row.status }}</span>
          </p>
        {% endif %}
      {% endfor %}
    </div>
  </section>

  <section class="panel">
    <h2>Sample object list</h2>
    <form method="get" action="/">
      <label>
        Filter by altitude band
        <select name="band">
          <option value="all" {% if selected_band == "all" %}selected{% endif %}>All bands</option>
          {% for label, lower, upper in bands %}
            <option value="{{ label }}" {% if selected_band == label %}selected{% endif %}>{{ label }}</option>
          {% endfor %}
        </select>
      </label>
      <button type="submit">Apply filter</button>
      <label>
        Search visible objects
        <input id="searchBox" type="search" placeholder="Try a name or operator">
      </label>
    </form>

    <div class="table-wrap">
      <table id="objectTable">
        <thead>
          <tr>
            <th>Demo ID</th>
            <th>Object name</th>
            <th>Altitude</th>
            <th>Inclination</th>
            <th>Orbit class</th>
            <th>Altitude band</th>
            <th>Operator</th>
          </tr>
        </thead>
        <tbody>
          {% for obj in objects %}
            <tr>
              <td>{{ obj.sat_id }}</td>
              <td>{{ obj.name }}</td>
              <td>{{ obj.altitude }} km</td>
              <td>{{ obj.inclination }}°</td>
              <td>{{ obj.orbit_type }}</td>
              <td>{{ obj.band }}</td>
              <td>{{ obj.operator }}</td>
            </tr>
          {% else %}
            <tr><td colspan="7" class="empty">No sample objects in this band.</td></tr>
          {% endfor %}
        </tbody>
      </table>
    </div>
  </section>
</main>
<script>
  const searchBox = document.getElementById("searchBox");
  searchBox.addEventListener("input", () => {
    const query = searchBox.value.toLowerCase();
    document.querySelectorAll("#objectTable tbody tr").forEach((row) => {
      row.hidden = !row.innerText.toLowerCase().includes(query);
    });
  });
</script>
</body>
</html>
"""


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
