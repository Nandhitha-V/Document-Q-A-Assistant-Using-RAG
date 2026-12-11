import requests
from pathlib import Path

TITLES = {
    "isro": "Indian Space Research Organisation",
    "chandrayaan3": "Chandrayaan-3",
    "mars_orbiter_mission": "Mars Orbiter Mission",
    "aditya_l1": "Aditya-L1",
    "gaganyaan": "Gaganyaan",
}
URL = "https://en.wikipedia.org/w/api.php"
HEADERS = {"User-Agent": "rag-college-project/1.0"}

Path("docs").mkdir(exist_ok=True)

for filename, title in TITLES.items():
    params = {
        "action": "query", "prop": "extracts", "explaintext": 1,
        "titles": title, "redirects": 1, "format": "json",
    }
    data = requests.get(URL, params=params, headers=HEADERS, timeout=30).json()
    page = next(iter(data["query"]["pages"].values()))
    text = page.get("extract", "")
    Path("docs", f"{filename}.txt").write_text(text, encoding="utf-8")
    print(filename, len(text), "characters")