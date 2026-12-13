import random
from datetime import datetime, timedelta
from odoo_client import OdooClient
from seeder.factory_config import COMPONENTS, FINISHED_GOODS, SCENARIO_15_ORDERS

class ScenarioSeeder:
    """
    Manages transactional ERP data: Inventory levels, Manufacturing Orders, and Scenario Resets.
    """
    def __init__(self, client: OdooClient, products: dict, boms: dict):
        self.client = client
        self.products = products
        self.boms = boms

    def reset_orders_and_stock(self, stock_multiplier: float = 1.0):
        """
        Cancels and deletes all existing Manufacturing Orders, then resets stock to initial levels.
        """
        print("[Scenario] Resetting existing Manufacturing Orders...")
        existing_mo_ids = self.client.execute(
            "mrp.production", "search", [[("state", "!=", "cancel")]]
        )
        if existing_mo_ids:
            self.client.execute("mrp.production", "action_cancel", [existing_mo_ids])

        all_mo_ids = self.client.execute("mrp.production", "search", [[]])
        if all_mo_ids:
            self.client.execute("mrp.production", "unlink", [all_mo_ids])
            print(f"   - Removed {len(all_mo_ids)} previous orders.")

        print(f"[Scenario] Setting initial warehouse inventory (multiplier: {stock_multiplier}x)...")
        location_ids = self.client.execute(
            "stock.location",
            "search",
            [[("usage", "=", "internal"), ("name", "=", "Stock")]]
        )
        stock_location_id = location_ids[0]

        for comp in COMPONENTS:
            prod_id = self.products[comp["code"]]
            target_qty = comp["default_stock"]*stock_multiplier
            self._set_stock_level(prod_id, stock_location_id, target_qty)

    def _set_stock_level(self, product_id: int, location_id: int, quantity: float):
        quant_ids = self.client.execute(
            "stock.quant", 
            "search", 
            [[("product_id", "=", product_id), ("location_id", "=", location_id)]]
        )
        if quant_ids:
            quant_id = quant_ids[0]
            self.client.execute(
                "stock.quant", "write", [[quant_id], {"inventory_quantity": quantity}]
            )
        else:
            quant_id = self.client.execute(
                "stock.quant",
                "create",
                [{
                    "product_id": product_id,
                    "location_id": location_id,
                    "inventory_quantity": quantity
                }]
            )
        self.client.execute("stock.quant", "action_apply_inventory", [[quant_id]])

    def load_baseline_15_orders(self):
        """
        Loads the deterministic 15-order scenario with all 5 planning anomalies.
        """
        self.reset_orders_and_stock(stock_multiplier=1.0)
        print("[Scenario] Creating 15 baseline Manufacturing Orders...")
        self._create_orders_from_list(SCENARIO_15_ORDERS)

    def load_scaled_scenario(self, num_orders: int = 50, seed: int = 42):
        """
        Generates a larger synthetic dataset for stress testing.
        """
        multiplier = max(1.0, (num_orders / 15.0) * 0.85)
        self.reset_orders_and_stock(stock_multiplier=round(multiplier, 1))

        print(f"[Scenario] Generating {num_orders} scaled Manufacturing Orders (seed={seed})...")
        random.seed(seed)
        fg_codes = [fg["code"] for fg in FINISHED_GOODS]
        scaled_orders = []

        horizon_days = max(5, num_orders // 3)
        for i in range(1, num_orders + 1):
            fg = random.choice(fg_codes)
            qty = random.randint(1, 4)
            start_day = random.randint(0, horizon_days)

            if i % 10 == 0:
                prio = "1"
                deadline_day = max(0, start_day - random.randint(1, 2))
                origin = f"VIP-SO-{200 + i}: URGENT Priority Contract"
            elif i % 7 == 0:
                prio = "0"
                deadline_day = start_day + random.randint(12, 20)
                origin = f"INTERNAL-STOCK-{200 + i}: Buffer Refill"
            elif i % 5 == 0:
                prio = "0"
                deadline_day = start_day
                origin = f"SO-{200 + i}: Express Client Order"
            else:
                prio = "0"
                deadline_day = start_day + random.randint(1, 4)
                origin = f"SO-{200 + i}: Standard Client"

            scaled_orders.append((fg, qty, start_day, deadline_day, prio, origin))

        self._create_orders_from_list(scaled_orders)

    def _create_orders_from_list(self, orders_plan: list):
        base_date = datetime.now().replace(hour=8, minute=0, second=0, microsecond=0)

        def dt_str(days_offset: int, hour_offset: int = 0) -> str:
            return (base_date + timedelta(days=days_offset, hours=hour_offset)).strftime("%Y-%m-%d %H:%M:%S")

        for idx, (fg_code, qty, start_day, deadline_day, prio, origin) in enumerate(
            orders_plan, start=1
        ):
            mo_id = self.client.execute(
                "mrp.production",
                "create",
                [{
                    "product_id": self.products[fg_code],
                    "product_qty": float(qty),
                    "bom_id": self.boms[fg_code],
                    "date_start": dt_str(start_day, hour_offset=0),
                    "date_deadline": dt_str(deadline_day, hour_offset=8),
                    "priority": prio,
                    "origin": origin
                }]
            )
            self.client.execute("mrp.production", "action_confirm", [[mo_id]])
            self.client.execute("mrp.production", "action_assign", [[mo_id]])
            print(
                f"   - MO #{idx:02d} (ID: {mo_id}): {qty}x {fg_code} | "
                f"Start: Day+{start_day} | Deadline: Day+{deadline_day} | Prio: {prio} | {origin}"
            )