import os
import xmlrpc.client
from dotenv import load_dotenv

load_dotenv()

class OdooClient:
    """
    Handles XML-RPC communication with the Odoo ERP instance.
    """
    def __init__(self):
        self.url = os.getenv("ODOO_URL")
        self.db = os.getenv("ODOO_DB")
        self.username = os.getenv("ODOO_USERNAME")
        self.password = os.getenv("ODOO_PASSWORD")

        # XML-RPC endpoints
        self.common = xmlrpc.client.ServerProxy(f"{self.url}/xmlrpc/2/common")
        self.models = xmlrpc.client.ServerProxy(f"{self.url}/xmlrpc/2/object")
        self.uid = None

    def connect(self) -> int:
        """
        Authenticates with Odoo and retrieves the user ID (uid).
        """
        try:
            self.uid = self.common.authenticate(
                self.db, self.username, self.password, {}
            )
            if not self.uid:
                raise ConnectionError("Authentification failed. Ceck your credentials in .env file")
            return self.uid
        except Exception as e:
            raise ConnectionError(f"Could not connect to Odoo at {self.url}: {e}")

    def execute(self, model: str, method: str, args: list, kwargs: dict = None):
        """
        Executes a method on a specific Odoo model (table).
        """
        if not self.uid:
            self.connect()
        if kwargs is None:
            kwargs = {}
        try:
            return self.models.execute_kw(
                self.db, self.uid, self.password, model, method, args, kwargs
            )
        except xmlrpc.client.Fault as fault:
            if "cannot marshal None" in fault.faultString:
                return True
            raise

if __name__ == "__main__":
    print("Testing connection to Odoo ERP")
    client = OdooClient()

    version_info = client.common.version()
    print(f"Odoo Server Version: {version_info.get('server_version')}")

    uid = client.connect()
    print(f"Successfully authenticated, user ID: {uid}")

    workcenter_count = client.execute("mrp.workcenter", "search_count", [[]])
    print(f"Manufactoring module check - Current Work Centers in DB: {workcenter_count}")