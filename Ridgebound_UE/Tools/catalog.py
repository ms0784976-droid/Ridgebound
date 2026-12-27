"""Build the Ridgebound DataTable interchange files and portable C++ constants offline."""
import argparse
from collections import Counter
import csv
import json
import math
from pathlib import Path
import re
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
OUT = Path("Content/Data/Blueprint")
HEADER = Path("Source/Ridgebound/Sim/Catalog.h")
# Only the development trip supplies these two parameters. Never shorten the campaign contract.
SLICE = dict(vehicle="summit", region="blackpine", contract="pine-supply",
             payloadKg=350, distanceM=1200)
LEGACY = {
    "Vehicles": "Name DisplayName ClassEN ClassAR Engine Drivetrain PowerHP TorqueNm ClearanceMm Backdrop DescriptionEN DescriptionAR",
    "Regions": "Name SceneVehicleId RegionEN RegionAR ElevationM TempC WeatherIcon ForecastEN ForecastAR TerrainEN TerrainAR DistanceKm Difficulty DescriptionEN DescriptionAR AdvisoryEN AdvisoryAR Backdrop",
    "Missions": "Name MapId Kind TitleEN TitleAR DescriptionEN DescriptionAR Difficulty DistanceKm DurationMin Reward RecommendedVehicleIds",
    "MenuLabels": "Name English Arabic",
}
MASTER = {
    "Vehicles": "Name DisplayName ClassEN ClassAR PowerHP TorqueNm Drivetrain Engine MassKg ClearanceMm TankL CargoKg TowKg PriceCR PurchaseRegionId MinUniqueRegionalContracts UnlockAR CapabilityAR TradeoffAR",
    "Regions": LEGACY["Regions"] + " CampaignOrder UnlockRegionId MinUniquePriorContracts AssetStatus",
    "Contracts": "id mapId order titleEN titleAR kind objectiveAR difficulty distanceKm durationMin rewardCR prerequisiteIds worldChangeAR recoveryAR recommendedVehicleIds shortObjectiveAR",
}
# Optional explicit constraints for future contract rows. Recommendations alone never lock a mission.
CONSTRAINTS = {"payloadKg", "requiredVehicleIds", "loanVehicleIds"}
ALIASES = {"id": "Name", "rewardCR": "Reward"}
INTEGERS = set("""PowerHP TorqueNm MassKg ClearanceMm TankL CargoKg TowKg PriceCR
MinUniqueRegionalContracts ElevationM TempC Difficulty Order DurationMin Reward
CampaignOrder MinUniquePriorContracts PayloadKg""".split())
EMPTY = {"UnlockRegionId", "PrerequisiteIds", "RequiredVehicleIds", "LoanVehicleIds"}
EXTRAS = {"challenge", "freeroam"}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def normalize(field):
    return ALIASES.get(field, field[0].upper() + field[1:])


def read(path, spec, optional=()):
    """Parse keyed UTF-8 rows. Fail on schema drift instead of silently dropping columns."""
    data = {}
    required = set(spec.split())
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        names = reader.fieldnames or []
        missing = required - set(names)
        extra = set(names) - required - set(optional)
        check(not missing and not extra and len(set(names)) == len(names),
              f"{path.name}: missing {sorted(missing)}, unexpected {sorted(extra)} or duplicate columns")
        for raw in reader:
            line = f"{path.name} line {reader.line_num}"
            check(None not in raw and None not in raw.values(), f"{line}: unequal row length")
            row = {normalize(k): v for k, v in raw.items() if v or k not in optional}
            name = row["Name"]
            check(re.fullmatch(r"[a-zA-Z0-9_-]+", name) and name.casefold() != "none",
                  f"{line}: invalid key {name!r}")
            check(name.casefold() not in data, f"{line}: duplicate key {name}")
            for field, value in row.items():
                at = f"{line} {name}.{field}"
                if field in EMPTY or (field == "Backdrop" and name == "tidewater"):
                    continue
                check(value.strip(), f"{at}: empty")
                if field in INTEGERS:
                    check(re.fullmatch(r"-?[0-9]+", value), f"{at}: expected integer, got {value!r}")
                    row[field] = int(value)
                    check(-2**31 <= row[field] < 2**31, f"{at}: int32 overflow")
                if field == "DistanceKm":
                    check(re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", value), f"{at}: invalid distance")
                    row[field] = float(value)
                    check(math.isfinite(row[field]) and 0 < row[field] <= 3.4e38, f"{at}: out of range")
                if field.endswith("AR") or field == "Arabic":
                    check(re.search("[\u0600-\u06FF]", value), f"{at}: Arabic text missing")
                if field.endswith("EN") or field == "English":
                    check(re.search("[A-Za-z]", value), f"{at}: English text missing")
            data[name.casefold()] = row
    check(data, f"{path.name}: no data rows")
    return {r["Name"]: r for r in data.values()}


def merge(current, previous):
    """Only enrich original rows. Any disagreement must be reconciled at source."""
    for name, old in previous.items():
        check(name in current, f"{name}: original row missing, migration required")
        new = current[name]
        for field in old.keys() & new.keys():
            check(old[field] == new[field],
                  f"{name}.{field}: legacy {old[field]!r} vs design {new[field]!r}")
        new.update(old)


def refs(row, column, allowed):
    value = row.get(column, "")
    keys = value.split("|") if value else []
    check(all(k in allowed for k in keys) and len(set(keys)) == len(keys),
          f"{row['Name']}.{column}: duplicate or unknown key in {value!r}")
    return set(keys)


def validate(regions, vehicles, contracts, activities, game):
    order = sorted(regions, key=lambda k: regions[k]["CampaignOrder"])
    check(order == ["blackpine", "redmesa", "whitefall", "tidewater"], "Region order or count")
    check(len(vehicles) == 36 and len(contracts) == 48 and len(activities) == 6,
          "Expected 36 vehicles, 48 contracts and six free/time activities")
    check(len({v["DisplayName"].casefold() for v in vehicles.values()}) == len(vehicles),
          "Duplicate vehicle display name")
    classes = Counter(v["ClassEN"] for v in vehicles.values())
    check(len(classes) == 6 and set(classes.values()) == {6}, "Vehicle class distribution")
    for index, name in enumerate(order):
        row = regions[name]
        check(row["SceneVehicleId"] in vehicles and 1 <= row["Difficulty"] <= 4, f"{name}: region card")
        check(row["CampaignOrder"] == index + 1 and
              row["UnlockRegionId"] == (order[index - 1] if index else "") and
              row["MinUniquePriorContracts"] == (6 if index else 0), f"{name}: invalid region unlock")
    for row in list(vehicles.values()) + list(regions.values()):
        path = row.get("Backdrop", "")
        if path:
            asset = (game / path).resolve()
            check(asset.is_relative_to((game / "assets").resolve()) and asset.is_file(),
                  f"{row['Name']}.Backdrop: missing or external asset {path!r}")
    for name, row in vehicles.items():
        for field in "PowerHP TorqueNm MassKg ClearanceMm TankL PriceCR".split():
            check(row[field] > 0, f"{name}.{field} must be positive")
        check(min(row["CargoKg"], row["TowKg"]) >= 0, f"{name}: negative capacity")
        check(row["PurchaseRegionId"] in regions and 0 <= row["MinUniqueRegionalContracts"] <= 12,
              f"{name}: unreachable purchase condition")
    for name, extra in activities.items():
        check(extra["MapId"] in regions and extra["Reward"] == 0 and
              1 <= extra["Difficulty"] <= 4 and extra["DurationMin"] >= 0, f"{name}: invalid extra activity")
        refs(extra, "RecommendedVehicleIds", vehicles)

    # A topological sort alone would miss a required vehicle unlocked only after this contract.
    # Explore unlocks until no new contract can be reached, counting each contract at most once.
    used = set()
    available = set()
    for region in order:
        pool = {k: c for k, c in contracts.items() if c["MapId"] == region}
        check(sorted(c["Order"] for c in pool.values()) == list(range(1, 13)),
              f"{region}: expected twelve ordered contracts")
        dependencies, options, loans = {}, {}, {}
        for name, row in pool.items():
            check(row["Kind"] not in EXTRAS and row["Reward"] > 0 and
                  row["DurationMin"] > 0 and 1 <= row["Difficulty"] <= 4, f"{name}: invalid contract")
            dependencies[name] = refs(row, "PrerequisiteIds", pool)
            check(name not in dependencies[name], f"{name}: self prerequisite")
            used.update(refs(row, "RecommendedVehicleIds", vehicles))
            required = refs(row, "RequiredVehicleIds", vehicles)
            loans[name] = refs(row, "LoanVehicleIds", vehicles)
            payload = row.get("PayloadKg", 0)
            check(payload >= 0, f"{name}: negative payload")
            options[name] = {v for v in (required or set(vehicles)) if vehicles[v]["CargoKg"] >= payload}
            check(options[name], f"{name}: payload exceeds every permitted vehicle")
        done = set()
        while True:
            available.update(k for k, v in vehicles.items() if v["PurchaseRegionId"] == region
                             and v["MinUniqueRegionalContracts"] <= len(done))
            if len(done) == len(pool):
                break
            ready = {k for k in pool.keys() - done if dependencies[k] <= done
                     and options[k] & (available | loans[k])}
            check(ready, f"{region}: cycle or unavailable vehicle without loan {sorted(pool.keys() - done)}")
            done.update(ready)
    check(used == vehicles.keys(), f"Vehicles missing recommendations {sorted(vehicles.keys()-used)}")
    k4, supply = vehicles[SLICE["vehicle"]], contracts[SLICE["contract"]]
    check(k4["PurchaseRegionId"] == SLICE["region"] and k4["MinUniqueRegionalContracts"] == 0,
          "summit: starter must be available immediately")
    check(supply["MapId"] == SLICE["region"] and not supply["PrerequisiteIds"]
          and "summit" in supply["RecommendedVehicleIds"].split("|")
          and (not supply.get("RequiredVehicleIds") or "summit" in supply["RequiredVehicleIds"].split("|"))
          and k4["CargoKg"] >= SLICE["payloadKg"] and supply.get("PayloadKg", 350) == SLICE["payloadKg"],
          "pine-supply: starter, payload or prerequisites mismatch")
    check(f"{SLICE['payloadKg']} كغ" in supply["ObjectiveAR"], "pine-supply: objective payload mismatch")


def header(vehicle, contract):
    return f"""#pragma once
// Generated by Tools/catalog.py. Edit source data, then regenerate.
namespace rb {{
constexpr int SupplyPay = {contract['Reward']};
constexpr float K4Mass = {vehicle['MassKg']}.f;
constexpr float CargoMass = {SLICE['payloadKg']}.f;
constexpr float SliceMeters = {SLICE['distanceM']}.f;
constexpr float ContractKm = {contract['DistanceKm']}f;
constexpr int K4PowerHP = {vehicle['PowerHP']};
constexpr int K4TorqueNm = {vehicle['TorqueNm']};
constexpr int K4TankL = {vehicle['TankL']};
}}
"""


def build(game, master):
    data = game / "UMG/Data"
    old = {k: read(data / f"DT_{k}.csv", spec) for k, spec in LEGACY.items()}
    tables = {k: read(master / f"{k}.csv", spec, CONSTRAINTS if k == "Contracts" else ())
              for k, spec in MASTER.items()}
    vehicles, regions, contracts = (tables[k] for k in ("Vehicles", "Regions", "Contracts"))
    extra = {k: v for k, v in old["Missions"].items() if v["Kind"] in EXTRAS}
    check((len(old["Vehicles"]), len(old["Regions"]), len(old["Missions"]), len(extra),
           len(old["MenuLabels"])) == (3, 3, 21, 6, 104),
          "Unexpected number of legacy records")
    check(not ({k.casefold() for k in contracts} & {k.casefold() for k in extra}),
          "Activity key reused as contract")
    merge(vehicles, old["Vehicles"])
    merge(regions, old["Regions"])
    merge(contracts, {k: v for k, v in old["Missions"].items() if k not in extra})
    validate(regions, vehicles, contracts, extra, game)
    tables["Activities"] = extra
    # Match FRidgebound*Row fields exactly. Keep the additive design data separately.
    views = dict(Vehicles=vehicles, Regions=regions, Missions={**contracts, **extra},
                 MenuLabels=old["MenuLabels"])
    generated = {}
    for table, records in views.items():
        generated[f"DT_{table}"] = [
            {field: records[key].get(field, "") for field in LEGACY[table].split()}
            for key in sorted(records)]
    generated["DesignCatalog"] = dict(version=1, slice=SLICE, **tables)
    generated["CatalogReport"] = {
        "counts": {k: len(v) for k, v in tables.items()},
        "legacyCounts": {k: len(v) for k, v in old.items()},
        "missingBackdrop": sorted(k for group in (regions, vehicles)
                                  for k, v in group.items() if not v.get("Backdrop")),
        "missingBilingualDescription": sorted(k for group in (vehicles, contracts)
                                             for k, v in group.items()
                                             if not v.get("DescriptionAR") or not v.get("DescriptionEN")),
        "regionsNeedingArt": {k: v["AssetStatus"] for k, v in regions.items()
                              if v["AssetStatus"] != "menu-reference"},
        "unspecifiedCampaignPayloadKg": sorted(k for k, v in contracts.items() if "PayloadKg" not in v),
        "firstCompletionCredits": sum(c["Reward"] for c in contracts.values()),
        "scope": "Source data only. No playtest, asset import or commercial clearance implied."
    }
    outputs = {OUT / f"{k}.json": (json.dumps(v, ensure_ascii=False, sort_keys=True, indent=2,
                                             allow_nan=False) + "\n").encode("utf-8")
               for k, v in generated.items()}
    outputs[HEADER] = header(vehicles["summit"], contracts["pine-supply"]).encode("ascii")
    return outputs


def sync(root, outputs, verify):
    """Validate every input before touching disk. Leave identical files alone to avoid rebuilds."""
    changed = [p for p, buf in outputs.items() if not (root / p).is_file() or (root / p).read_bytes() != buf]
    if verify:
        check(not changed, "Outdated or missing files: " + ", ".join(map(str, changed)))
    for relative in changed:
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as output:
            temp = Path(output.name)
            output.write(outputs[relative])
        try:
            temp.replace(target)
        finally:
            temp.unlink(missing_ok=True)
    return len(changed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail on drift without writing files")
    parser.add_argument("--game", type=Path, default=ROOT.parent / "Ridgebound_Final")
    parser.add_argument("--master", type=Path, default=ROOT.parent / "Ridgebound_Master")
    args = parser.parse_args()
    try:
        count = sync(ROOT, build(args.game, args.master), args.check)
    except (ValueError, csv.Error, OSError) as error:
        print(f"Catalog error: {error}", file=sys.stderr)
        return 1
    print(f"Validated 4 regions, 36 vehicles, 48 contracts and 6 side activities. Changed files: {count}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
