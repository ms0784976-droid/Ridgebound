"""Offline regression tests. All mutations and output writes stay in temporary directories."""
import csv
import json
from pathlib import Path
import shutil
import tempfile
import unittest

import catalog as c


class Catalog(unittest.TestCase):
    def setUp(self):
        self.game = c.ROOT.parent / "Ridgebound_Final"
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.temp = Path(self.scratch.name)
        self.design = self.temp / "design"
        self.design.mkdir()
        for table in c.MASTER:
            shutil.copyfile(c.ROOT.parent / "Ridgebound_Master" / (table + ".csv"),
                            self.design / (table + ".csv"))

    def build(self):
        return c.build(self.game, self.design)

    def mutate(self, table, name=None, reverse=False, **values):
        path = self.design / (table + ".csv")
        with path.open(encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            names = reader.fieldnames
        if reverse:
            rows.reverse()
        else:
            target = next(row for row in rows if row.get("Name", row.get("id")) == name)
            target.update(values)
            names.extend(k for k in values if k not in names)
        with path.open("w", encoding="utf-8-sig", newline="") as out:
            writer = csv.DictWriter(out, fieldnames=names)
            writer.writeheader()
            writer.writerows(rows)

    def test_lossless_legacy_views(self):
        generated = self.build()
        for key, fields in c.LEGACY.items():
            rows = c.read(self.game / f"UMG/Data/DT_{key}.csv", fields)
            view = json.loads(generated[c.OUT / f"DT_{key}.json"])
            by_name = {row["Name"]: row for row in view}
            self.assertEqual(len(by_name), len(view))
            for name, row in rows.items():
                self.assertEqual(by_name[name], row)
        table = json.loads(generated[c.OUT / "DesignCatalog.json"])
        self.assertEqual(len(table["Contracts"]), 48)
        self.assertEqual(len(table["Activities"]), 6)
        self.assertFalse(table["Contracts"].keys() & table["Activities"].keys())
        self.assertEqual(table["Contracts"]["pine-supply"]["DistanceKm"], 12.8)
        self.assertEqual(table["slice"]["distanceM"], 1200)
        self.assertEqual(table["Regions"]["tidewater"]["Backdrop"], "")
        self.assertIn(b"constexpr float K4Mass = 2590.f;", generated[c.HEADER])
        self.assertIn(b"constexpr float CargoMass = 350.f;", generated[c.HEADER])
        self.assertIn(b"constexpr int SupplyPay = 1800;", generated[c.HEADER])

    def test_no_duplicates_after_reimport_or_reordering(self):
        baseline = self.build()
        self.assertEqual(c.sync(self.temp, baseline, False), len(baseline))
        for table in c.MASTER:
            self.mutate(table, reverse=True)
        reordered = self.build()
        self.assertEqual(baseline, reordered)
        self.assertEqual(c.sync(self.temp, reordered, False), 0)
        self.assertEqual(c.sync(self.temp, reordered, True), 0)
        (self.temp / c.HEADER).write_bytes(b"modified")
        with self.assertRaisesRegex(ValueError, "Catalog.h"):
            c.sync(self.temp, reordered, True)
        self.assertEqual((self.temp / c.HEADER).read_bytes(), b"modified")

    def test_duplicate_fname(self):
        self.mutate("Vehicles", "reed", Name="SUMMIT")
        with self.assertRaisesRegex(ValueError, "duplicate key"):
            self.build()

    def test_legacy_conflict_has_key_and_both_values(self):
        self.mutate("Contracts", "pine-supply", rewardCR=999)
        with self.assertRaisesRegex(ValueError, "pine-supply.Reward: legacy 1800 vs design 999"):
            self.build()

    def test_invalid_translation(self):
        self.mutate("Contracts", "pine-cable", objectiveAR="placeholder")
        with self.assertRaisesRegex(ValueError, "pine-cable.ObjectiveAR"):
            self.build()

    def test_unknown_column(self):
        self.mutate("Vehicles", "summit", UnknownValue=4)
        with self.assertRaisesRegex(ValueError, "UnknownValue"):
            self.build()

    def test_negative_tank(self):
        self.mutate("Vehicles", "summit", TankL=-2)
        with self.assertRaisesRegex(ValueError, "summit.TankL"):
            self.build()

    def test_invalid_first_load(self):
        self.mutate("Vehicles", "summit", CargoKg=349)
        with self.assertRaisesRegex(ValueError, "pine-supply"):
            self.build()

    def test_overweight_contract(self):
        self.mutate("Contracts", "pine-logs", payloadKg=50000)
        with self.assertRaisesRegex(ValueError, "pine-logs: payload"):
            self.build()

    def test_self_unlock(self):
        self.mutate("Contracts", "pine-rescue", prerequisiteIds="pine-rescue")
        with self.assertRaisesRegex(ValueError, "pine-rescue: self"):
            self.build()

    def test_cyclic_unlocks(self):
        self.mutate("Contracts", "pine-rescue", prerequisiteIds="pine-night")
        with self.assertRaisesRegex(ValueError, "cycle.*pine-rescue"):
            self.build()

    def test_cross_region_prerequisite(self):
        self.mutate("Contracts", "pine-rescue", prerequisiteIds="mesa-supply")
        with self.assertRaisesRegex(ValueError, "pine-rescue.PrerequisiteIds"):
            self.build()

    def test_missing_recommendation(self):
        self.mutate("Contracts", "pine-pump", recommendedVehicleIds="no-such-truck")
        with self.assertRaisesRegex(ValueError, "pine-pump.RecommendedVehicleIds"):
            self.build()

    def test_impossible_purchase_then_explicit_loan(self):
        self.mutate("Contracts", "pine-logs", requiredVehicleIds="boreal")
        self.mutate("Vehicles", "boreal", MinUniqueRegionalContracts=12)
        with self.assertRaisesRegex(ValueError, "unavailable vehicle.*pine-logs"):
            self.build()
        self.mutate("Contracts", "pine-logs", loanVehicleIds="boreal")
        self.build()

    def test_dangling_region_id(self):
        self.mutate("Regions", "tidewater", UnlockRegionId="wrong")
        with self.assertRaisesRegex(ValueError, "tidewater: invalid region unlock"):
            self.build()


if __name__ == "__main__":
    unittest.main(verbosity=2)
