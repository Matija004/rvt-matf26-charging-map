import json
import os
import urllib.parse
import urllib.request
from decimal import Decimal

from functions.db import table
from functions.towns import town_from_address

OCM_URL = "https://api.openchargemap.io/v3/poi"



def fetch_chargers():
    """Preuzimamo punjace iz Srbije sa Open Charge Map API-ja."""

    params = {
        "key": os.environ["OCM_API_KEY"],
        "countrycode": "RS",
        "maxresults": 200,
        "compact": "true",
        "verbose": "false"
    }

    url = OCM_URL + "?" + urllib.parse.urlencode(params)

    request = urllib.request.Request(url)

    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response, parse_float=Decimal)


        return json.load(response, parse_float=Decimal)


def to_item(charger):
    """Od jednog punjaca pravimo jedan zapis za DynamoDB."""

    address = charger.get("AddressInfo") or {}

    town = town_from_address(address)

    item = {
        "chargerId": str(charger["ID"]),
        "townRaw": address.get("Town") or "",
        "title": address.get("Title") or "",
        "addressLine1": address.get("AddressLine1") or "",
        "postcode": address.get("Postcode") or "",
        "latitude": address.get("Latitude"),
        "longitude": address.get("Longitude"),
        "numberOfPoints": charger.get("NumberOfPoints"),
        "isRecentlyVerified": charger.get("IsRecentlyVerified", False)
    }

    # DynamoDB ne dozvoljava prazan string kao kljuc indeksa
    if town:
        item["town"] = town

    return item

def handler(event, context):
    # TODO: fetch the chargers, turn each one into an item and write them all into the table.
    #       table.batch_writer() writes many items at once.
    # TODO: return something short to look at in the logs, for example how many chargers were written
    items = [to_item(charger) for charger in fetch_chargers]
    with table.batch_writter() as batch:
        for item in items:
            batch.put_item(Item=item)
    print(f"Written {len(items)} chargers")
    return {"written": len(items)}