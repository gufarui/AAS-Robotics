"""Shared helpers and platform type shells. Sources are cited next to each value."""

from __future__ import annotations

from ..builder import MLP, Unknown

AAS = "urn:aas-robotics:aas:"
ASSET = "urn:aas-robotics:asset:"


def sm(aas_id: str, submodel: str, path: str = "") -> str:
    return f"sm:{aas_id}/sm/{submodel}" + (f"#{path}" if path else "")


def signals(*items: dict) -> dict:
    return {f"Signal{i + 1}": s for i, s in enumerate(items)}


def sig(name: str, direction: str, kind: str, scope: str, dim, **opt) -> dict:
    d = {"Name": name, "Direction": direction, "Kind": kind, "BodyScope": scope, "Dimension": dim}
    for k in ("Frame", "Representation", "Resolution", "RateHz"):
        if k in opt:
            d[k] = opt[k]
    return d


def numbered(prefix: str, items: list) -> dict:
    return {f"{prefix}{i + 1}": v for i, v in enumerate(items)}


G1_ID = AAS + "UnitreeG1"
R1_ID = AAS + "UnitreeR1"

# https://www.unitree.com/g1 and https://www.unitree.com/R1 returned HTTP 200 on 2026-12-09.
PLATFORMS = [
    {
        "id": G1_ID, "idShort": "UnitreeG1", "assetKind": "Type",
        "globalAssetId": ASSET + "unitree-g1",
        "description": "Unitree G1 humanoid platform type. Variants differ in DoF and hands.",
        "submodels": {"Nameplate": {
            "URIOfTheProduct": "https://www.unitree.com/g1",
            "ManufacturerName": MLP("Unitree Robotics"),
            "ManufacturerProductDesignation": MLP("G1 humanoid robot"),
            "ManufacturerProductType": "G1",
        }},
    },
    {
        "id": R1_ID, "idShort": "UnitreeR1", "assetKind": "Type",
        "globalAssetId": ASSET + "unitree-r1",
        "description": "Unitree R1 humanoid platform type.",
        "submodels": {"Nameplate": {
            "URIOfTheProduct": "https://www.unitree.com/R1",
            "ManufacturerName": MLP("Unitree Robotics"),
            "ManufacturerProductDesignation": MLP("R1 humanoid robot"),
            "ManufacturerProductType": "R1",
        }},
    },
]

NOT_STATED = "Not stated in the sources checked on 2026-12-09."


def unknown(reason: str = NOT_STATED, status: str = "unknown") -> Unknown:
    return Unknown(reason, status)
