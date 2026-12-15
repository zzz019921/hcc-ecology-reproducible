# -*- coding: utf-8 -*-
import json
import urllib.request

URL = "https://api.platform.opentargets.org/api/v4/graphql"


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
        print("HTTP", e.code, "body:", e.read().decode("utf-8", "replace"))
        raise


if __name__ == "__main__":
    print(json.dumps(gql("{ meta { version dataVersion } }"), indent=2))
