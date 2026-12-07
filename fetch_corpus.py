import re, time, pathlib, httpx

TITLES = """Apollo 11|Apollo 13|Apollo program|Apollo 8|Apollo 17|Mercury program|Project Gemini|Skylab
Space Shuttle|Space Shuttle Challenger disaster|Space Shuttle Columbia disaster|International Space Station
Mir|Salyut 1|Sputnik 1|Sputnik 2|Vostok 1|Yuri Gagarin|Valentina Tereshkova|Alan Shepard|John Glenn
Neil Armstrong|Buzz Aldrin|Sally Ride|NASA|European Space Agency|Roscosmos|Indian Space Research Organisation
Chandrayaan-3|Mars Orbiter Mission|China National Space Administration|Chang'e 4|Tiangong space station
SpaceX|Falcon 9|SpaceX Starship|Blue Origin|Saturn V|Space Launch System|Hubble Space Telescope
James Webb Space Telescope|Voyager 1|Voyager 2|Pioneer 10|Cassini–Huygens|Galileo (spacecraft)|New Horizons
Juno (spacecraft)|Curiosity (rover)|Perseverance (rover)|Spirit (rover)|Opportunity (rover)|Viking program
Mars Pathfinder|Mars|Moon|Jupiter|Saturn|Europa (moon)|Titan (moon)|Venus|Mercury (planet)
Rosetta (spacecraft)|OSIRIS-REx|Artemis program|Kepler space telescope|Space Race|Laika""".replace("\n", "|").split("|")

out = pathlib.Path("data/docs")
out.mkdir(parents=True, exist_ok=True)
HEADERS = {"User-Agent": "semantic-cache-rag/0.1 (student project; https://github.com/MEDABALIMIMONICAMARNINA) httpx"}
URL = "https://en.wikipedia.org/w/api.php"


def fetch(c, title):
    params = {"action": "query", "prop": "extracts", "exlimit": 1, "explaintext": 1,
              "titles": title, "format": "json", "redirects": 1}
    for attempt in range(4):
        try:
            r = c.get(URL, params=params)
            if r.status_code == 200 and r.text.lstrip().startswith("{"):
                return r.json()
            print(f"  attempt {attempt + 1}: HTTP {r.status_code}, body: {r.text[:80]!r}")
        except Exception as e:
            print(f"  attempt {attempt + 1}: {type(e).__name__}: {e}")
        time.sleep(2 * (attempt + 1))
    return None


ok = 0
with httpx.Client(headers=HEADERS, timeout=60, follow_redirects=True) as c:
    for t in TITLES:
        t = t.strip()
        data = fetch(c, t)
        if not data:
            print("FAILED:", t); continue
        page = next(iter(data["query"]["pages"].values()))
        text = page.get("extract", "")
        if len(text) < 1500:
            print("skip (too short or missing):", t); continue
        name = re.sub(r"[^a-z0-9]+", "_", t.lower()).strip("_")
        (out / f"{name}.txt").write_text(f"{page['title']}\n\n{text}", encoding="utf-8")
        ok += 1
        print(f"{ok:3d} saved {name}")
        time.sleep(0.5)
print("total documents:", ok)
