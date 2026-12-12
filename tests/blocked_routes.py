"""Former manual metadata audit. Check denials without any HTTP client."""
from sources import authorize

if __name__ == "__main__":
    for endpoint in ("api.stlouisfed.org/fred/series", "fred.stlouisfed.org/graph/fredgraph.csv", "alfred.stlouisfed.org/series"):
        try:
            authorize("https://" + endpoint)
        except PermissionError:
            continue
        raise SystemExit("Blocked data route available")
