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

    # Parametri koje saljemo API-ju
    params = {
        "key": os.environ["OCM_API_KEY"],
        "countrycode": "RS",
        "maxresults": 200,
        "compact": "true",
        "verbose": "false"
    }

    # Formiramo URL sa parametrima
    url = OCM_URL + "?" + urllib.parse.urlencode(params)

    # Dodajemo User-Agent da nam OCM ne bi odbio zahtev
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "ev-chargers-matf/1.0"}
    )

    # DynamoDB ne prihvata float pa koristimo Decimal
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response, parse_float=Decimal)


def to_item(charger):
    """Od jednog punjaca pravimo jedan zapis za DynamoDB."""

    address = charger.get("AddressInfo") or {}

    # Normalizujemo naziv grada zbog pretrage
    town = town_from_address(address)

    item = {
        "chargerId": str(charger["ID"]),
        "town": town,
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
    return {
        key: value
        for key, value in item.items()
        if value not in (None, "")
    }


def handler(event, context):
    """Preuzimamo punjace i upisujemo ih u DynamoDB."""

    # Od svakog punjaca pravimo jedan zapis
    items = [to_item(charger) for charger in fetch_chargers()]

    # Upisujemo vise zapisa odjednom
    with table.batch_writer() as batch:
        for item in items:
            batch.put_item(Item=item)

    print(f"Written {len(items)} chargers")

    return {
        "written": len(items)
    }