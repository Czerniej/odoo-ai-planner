from odoo_client import OdooClient
from seeder.factory_config import WORKCENTERS, COMPONENTS, FINISHED_GOODS, BOM_DEFINITIONS


class MasterDataSeeder:
    """
    Seeds static ERP Master Data: Work Centers, Products, and Bills of Materials.
    """

    def __init__(self, client: OdooClient):
        self.client = client
        self.workcenters = {}
        self.products = {}
        self.boms = {}

    def _get_or_create(self, model: str, search_domain: list, values: dict) -> int:
        existing_ids = self.client.execute(model, "search", [search_domain])
        if existing_ids:
            self.client.execute(model, "write", [existing_ids, values])
            return existing_ids[0]
        return self.client.execute(model, "create", [values])

    def seed_all_master_data(self):
        self._seed_workcenters()
        self._seed_products()
        self._seed_boms()
        return self.workcenters, self.products, self.boms

    def _seed_workcenters(self):
        print("[Master Data] 1/3: Syncing Work Centers...")
        for wc in WORKCENTERS:
            wc_id = self._get_or_create(
                "mrp.workcenter",
                [("code", "=", wc["code"])],
                {
                    "name": wc["name"],
                    "code": wc["code"],
                    "time_efficiency": 100.0,
                    "default_capacity": wc["capacity"],
                    "costs_hour": wc.get("cost_per_hour", 0.0),
                },
            )
            self.workcenters[wc["code"]] = wc_id

    def _seed_products(self):
        print("[Master Data] 2/3: Syncing Component and Finished Good definitions...")
        for item in COMPONENTS + FINISHED_GOODS:
            cost = item.get("cost", 0.0)
            price = item.get("price", cost)
            prod_id = self._get_or_create(
                "product.product",
                [("default_code", "=", item["code"])],
                {
                    "name": item["name"],
                    "default_code": item["code"],
                    "type": "product",
                    "standard_price": cost,
                    "list_price": price,
                },
            )
            self.products[item["code"]] = prod_id

    def _seed_boms(self):
        print("[Master Data] 3/3: Syncing Bills of Materials and Routings...")
        for fg_code, data in BOM_DEFINITIONS.items():
            fg_prod_id = self.products[fg_code]
            prod_info = self.client.execute(
                "product.product", "read", [[fg_prod_id], ["product_tmpl_id"]]
            )[0]
            tmpl_id = prod_info["product_tmpl_id"][0]

            existing_bom = self.client.execute(
                "mrp.bom", "search", [[("product_tmpl_id", "=", tmpl_id)]]
            )
            if existing_bom:
                self.boms[fg_code] = existing_bom[0]
                continue

            bom_lines = [
                (0, 0, {"product_id": self.products[c_code], "product_qty": qty})
                for c_code, qty in data["components"]
            ]
            op_lines = [
                (
                    0,
                    0,
                    {
                        "name": op_name,
                        "workcenter_id": self.workcenters[wc_code],
                        "time_cycle_manual": duration,
                        "sequence": idx * 10,
                    },
                )
                for idx, (op_name, wc_code, duration) in enumerate(data["operations"], start=1)
            ]

            bom_id = self.client.execute(
                "mrp.bom",
                "create",
                [
                    {
                        "product_tmpl_id": tmpl_id,
                        "product_id": fg_prod_id,
                        "product_qty": 1.0,
                        "type": "normal",
                        "bom_line_ids": bom_lines,
                        "operation_ids": op_lines,
                    }
                ],
            )
            self.boms[fg_code] = bom_id