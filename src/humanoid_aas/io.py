"""AASX export and import, and loading from an AAS repository REST API (AAS Part 2 v3)."""

from __future__ import annotations

import base64
import json
import urllib.request
from pathlib import Path

from basyx.aas import model
from basyx.aas.adapter import aasx
from basyx.aas.adapter.json import AASToJsonEncoder, StrictAASFromJsonDecoder

# basyx-python-sdk 2.2.0 writes "specificAssetIds": [] for every Entity, which the AAS metamodel
# forbids (lists are either absent or non-empty; reported by aas_test_engines 1.0.3). Omit empty lists.
_entity_to_json = AASToJsonEncoder._entity_to_json.__func__


def _entity_to_json_nonempty(cls, obj):
    data = _entity_to_json(cls, obj)
    if not data.get("specificAssetIds"):
        data.pop("specificAssetIds", None)
    return data


AASToJsonEncoder._entity_to_json = classmethod(_entity_to_json_nonempty)


def write_aasx(store: model.DictIdentifiableStore, path: Path) -> None:
    aas_ids = [o.id for o in store if isinstance(o, model.AssetAdministrationShell)]
    files = aasx.DictSupplementaryFileContainer()
    with aasx.AASXWriter(str(path)) as w:
        w.write_aas(aas_ids, store, files, write_json=True)


def read_aasx(path: Path) -> model.DictIdentifiableStore:
    store: model.DictIdentifiableStore = model.DictIdentifiableStore()
    files = aasx.DictSupplementaryFileContainer()
    with aasx.AASXReader(str(path)) as r:
        r.read_into(store, files)
    return store


def _get(url: str) -> dict:
    with urllib.request.urlopen(url, timeout=30) as resp:
        return json.loads(resp.read().decode())


def _paged(url: str) -> list[dict]:
    out, cursor = [], None
    while True:
        u = url + ("?limit=200" + (f"&cursor={cursor}" if cursor else ""))
        page = _get(u)
        out += page.get("result", [])
        cursor = (page.get("paging_metadata") or {}).get("cursor")
        if not cursor:
            return out


def load_rest(base: str) -> model.DictIdentifiableStore:
    """Fetch every shell and submodel from a BaSyx AAS environment and decode them."""
    store: model.DictIdentifiableStore = model.DictIdentifiableStore()
    for kind in ("shells", "submodels"):
        for obj in _paged(f"{base.rstrip('/')}/{kind}"):
            store.add(json.loads(json.dumps(obj), cls=StrictAASFromJsonDecoder))
    return store


def b64url(s: str) -> str:
    return base64.urlsafe_b64encode(s.encode()).decode().rstrip("=")
