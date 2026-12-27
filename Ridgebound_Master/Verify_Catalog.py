"""Offline consistency checks for the proposed Ridgebound design tables.
Python 3.10+ standard library only. Usage: python Verify_Catalog.py [Ridgebound_Final]
"""
import csv
from pathlib import Path
from collections import Counter
from decimal import Decimal
import sys

BASE = Path(__file__).resolve().parent
REGIONS = ("blackpine", "redmesa", "whitefall", "tidewater")


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def catalog():
    regions = read(BASE / 'Regions.csv')
    fleet = read(BASE / 'Vehicles.csv')
    routes = read(BASE / 'Contracts.csv')
    vehicles = {v['Name']: v for v in fleet}
    contracts = {c['id']: c for c in routes}
    require(len(fleet) == len(vehicles) == 36, 'Duplicate or missing vehicle ID')
    require(len(routes) == len(contracts) == 48, 'Duplicate or missing contract ID')
    require(all(x.strip() for x in list(contracts) + list(vehicles)), 'Empty row key')
    require(tuple(r['Name'] for r in sorted(regions, key=lambda row: int(row['CampaignOrder']))) == REGIONS, 'Unexpected region sequence')
    for r in regions:
        idx = REGIONS.index(r['Name'])
        require(int(r['CampaignOrder']) == idx + 1, 'Campaign order')
        require(r['UnlockRegionId'] == (REGIONS[idx-1] if idx else ''), 'Region prerequisite')
        require(int(r['MinUniquePriorContracts']) == (6 if idx else 0), 'Unlock threshold')
        require(r['SceneVehicleId'] in vehicles and int(r['DistanceKm']) > 0 and 1 <= int(r['Difficulty']) <= 4, 'Region card')
        require(bool(r['Backdrop']) == (r['Name'] != 'tidewater'), 'Revise region asset status')
    print('Regions', len(regions), 'target network km', sum(int(r['DistanceKm']) for r in regions))
    classes = Counter(v['ClassEN'] for v in fleet)
    require(len(classes) == 6 and set(classes.values()) == {6}, 'Unexpected fleet distribution')
    require(len(set(v['DisplayName'] for v in fleet)) == len(fleet), 'Duplicate display name')
    for v in fleet:
        require(v['PurchaseRegionId'] in REGIONS, v['Name'])
        require(0 <= int(v['MinUniqueRegionalContracts']) <= 12, v['Name'])
        for field in ('PowerHP','TorqueNm','MassKg','ClearanceMm','TankL','PriceCR'):
            require(int(v[field]) > 0, v['Name'] + ' ' + field)
        require(min(int(v['CargoKg']), int(v['TowKg'])) >= 0, 'Negative load rating')
    require(int(vehicles['summit']['CargoKg']) >= 350 and 'summit' in contracts['pine-supply']['recommendedVehicleIds'].split('|'), 'First test load')
    recommended = set()
    for region in REGIONS:
        pool = [r for r in routes if r['mapId'] == region]
        require(sorted(int(r['order']) for r in pool) == list(range(1,13)), 'Order in ' + region)
        dependencies = {}
        for r in pool:
            refs = set(r['recommendedVehicleIds'].split('|'))
            require(refs <= vehicles.keys(), 'Missing recommendation in ' + r['id'])
            recommended.update(refs)
            require(all(r[k].strip() for k in ('titleAR','titleEN','objectiveAR','recoveryAR','worldChangeAR')),r['id'])
            require(1 <= int(r['difficulty']) <= 4 and int(r['rewardCR'])>0, r['id'])
            require(Decimal(r['distanceKm']) > 0 and int(r['durationMin']) > 0, r['id'])
            dependencies[r['id']] = set(filter(None,r['prerequisiteIds'].split('|')))
        done = set()
        while len(done) < len(pool):
            ready = {k for k, deps in dependencies.items() if deps <= done} - done
            require(ready, 'Cycle or missing requirement in ' + region)
            done.update(ready)
        print(region, 'reachable', len(done), 'gross CR', sum(int(r['rewardCR']) for r in pool))
    require(recommended == vehicles.keys(), 'Some models lack a route recommendation')
    gross = sum(int(r['rewardCR']) for r in routes)
    prices = [int(v['PriceCR']) for v in fleet]
    minutes = sum(int(r['durationMin']) for r in routes)
    print('Fleet',len(fleet),'price range',min(prices),max(prices),'CR')
    print('Collection excluding starter',sum(prices)-int(vehicles['summit']['PriceCR']),'CR')
    print('Contracts',len(routes),'first-clear CR',gross,'estimated minutes',minutes)
    print('Cumulative route length',sum(Decimal(r['distanceKm']) for r in routes),'km')
    return vehicles, contracts


def compare_legacy(game, vehicles, contracts):
    data = game / 'UMG' / 'Data'
    regions = {r['Name']: r for r in read(BASE / 'Regions.csv')}
    old_regions = read(data / 'DT_Regions.csv')
    require({r['Name'] for r in old_regions} == set(REGIONS[:3]), 'Original region keys')
    for old in old_regions:
        new = regions[old['Name']]
        require(all(new[k] == v for k, v in old.items()), 'Changed original region data ' + old['Name'])
        require((game / new['Backdrop']).is_file(), 'Missing original backdrop')
    old_fleet = read(data / 'DT_Vehicles.csv')
    require({v['Name'] for v in old_fleet} == {'summit', 'ember', 'boreal'}, 'Original vehicle keys')
    for old in old_fleet:
        new = vehicles[old['Name']]
        for field in ('DisplayName','ClassEN','ClassAR','Engine','Drivetrain','PowerHP','TorqueNm','ClearanceMm'):
            require(old[field] == new[field],old['Name']+' '+field)
    count = 0
    for old in read(data / 'DT_Missions.csv'):
        if old['Kind'] in ('freeroam', 'challenge'):
            continue
        count += 1
        new = contracts[old['Name']]
        for a,b in [('MapId','mapId'),('TitleEN','titleEN'),('TitleAR','titleAR'),('Kind','kind'),('Difficulty','difficulty'),
                    ('Reward','rewardCR'),('DurationMin','durationMin'),('RecommendedVehicleIds','recommendedVehicleIds')]:
            require(old[a] == new[b],old['Name']+' '+a)
        require(Decimal(old['DistanceKm']) == Decimal(new['distanceKm']),old['Name'])
    require(count == 15, 'Original contract count')
    print('Legacy comparison passed for three regions, three models and 15 contracts')


if __name__ == '__main__':
    models, missions = catalog()
    game = Path(sys.argv[1]) if len(sys.argv)>1 else BASE.parent / 'Ridgebound_Final'
    if len(sys.argv)>1 or game.is_dir():
        compare_legacy(game, models, missions)
    else:
        print('Original project unavailable. Skipped comparison.')
    print('Data checks passed. Gameplay and balance still require playtesting.')
