# -*- coding: utf-8 -*-
import json
import urllib.request
import urllib.error

URL = "https://api.platform.opentargets.org/api/v4/graphql"

QUERY = """
query {
  target(ensemblId: "ENSG00000167468") {
    approvedSymbol
    isEssential
    depMapEssentiality {
      tissueId
      tissueName
      screens {
        depmapId
        cellLineName
        geneEffect
        expression
      }
    }
  }
}
"""

payload = json.dumps({"query": QUERY}).encode("utf-8")
req = urllib.request.Request(URL, data=payload,
                             headers={"Content-Type": "application/json"}, method="POST")
try:
    with urllib.request.urlopen(req, timeout=60) as resp:
        print(json.dumps(json.loads(resp.read().decode()), indent=2)[:3000])
except urllib.error.HTTPError as e:
    print("HTTP", e.code, e.read().decode("utf-8", "replace"))
