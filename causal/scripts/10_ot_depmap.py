# -*- coding: utf-8 -*-
"""Query Open Targets for cancer-dependency (DepMap/Project Score) evidence."""
import json
import urllib.request
import urllib.error

URL = "https://api.platform.opentargets.org/api/v4/graphql"
GENES = {
    "FABP5": "ENSG00000164687",
    "LCN2": "ENSG00000148346",
    "SLC7A11": "ENSG00000151012",
    "GPX4": "ENSG00000167468",
}


def gql(query, variables=None):
    payload = json.dumps({"query": query, "variables": variables or {}}).encode("utf-8")
    req = urllib.request.Request(
        URL, data=payload,
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        print("HTTP", e.code, e.read().decode("utf-8", "replace"))
        raise


INTROSPECT = """
{
  __type(name: "DepMapEssentiality") {
    fields {
      name
      type { name kind ofType { name kind ofType { name kind } } }
    }
  }
}
"""

if __name__ == "__main__":
    res = gql(INTROSPECT)
    t = res["data"]["__type"]
    if t is None:
        print("type name not found")
    else:
        for f in t["fields"]:
            print(f["name"], "->", f["type"])
