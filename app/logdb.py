import sqlite3, time

DB = "requests.db"


def log_request(query, route, model, tokens_in, tokens_out, cost, latency_ms, cache_hit, cache_score=None):
    conn = sqlite3.connect(DB)
    try:
        conn.execute("""CREATE TABLE IF NOT EXISTS request_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL, query TEXT, route TEXT, model TEXT,
            tokens_in INTEGER, tokens_out INTEGER, cost REAL, latency_ms INTEGER,
            cache_hit INTEGER, cache_score REAL)""")
        conn.execute("INSERT INTO request_log (ts, query, route, model, tokens_in, tokens_out, cost, "
                     "latency_ms, cache_hit, cache_score) VALUES (?,?,?,?,?,?,?,?,?,?)",
                     (time.time(), query, route, model, tokens_in, tokens_out, cost,
                      latency_ms, cache_hit, cache_score))
        conn.commit()
    finally:
        conn.close()
