import argparse
from odoo_client import OdooClient
from seeder.master_seeder import MasterDataSeeder
from seeder.scenario_seeder import ScenarioSeeder

def main():
    parser = argparse.ArgumentParser(description="Aerotech Drones ERP Data Seeder")
    parser.add_argument(
        "--count", type=int,
        default=15,
        help="Number of Manufacturing Orders to generate (15 = deterministic baseline, >15 = scaled scenario)"
    )
    args = parser.parse_args()

    print("AeroTech Drones ERP Seeder ")
    client = OdooClient()
    client.connect()

    master_seeder = MasterDataSeeder(client)
    _, products, boms = master_seeder.seed_all_master_data()

    scenario_seeder = ScenarioSeeder(client, products, boms)
    if args.count == 15:
        scenario_seeder.load_baseline_15_orders()
    else:
        scenario_seeder.load_scaled_scenario(num_orders=args.count)

    print("\nSeeding completed successfully!")

if __name__ == "__main__":
    main()