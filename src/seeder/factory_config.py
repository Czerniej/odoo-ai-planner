"""
Declarative configuration of the AeroTech Drones manufacturing model and test scenarios (Master Data & Transactional Data definitions).
"""
WORKCENTERS = [
    {
        "code": "WC-01",
        "name": "CNC & Frame Processing",
        "capacity": 1.0,
        "cost_per_hour": 120.0
    },
    {
        "code": "WC-02",
        "name": "SMT & Electronics Assembly",
        "capacity": 1.0,
        "cost_per_hour": 150.0
    },
    {
        "code": "WC-03",
        "name": "Final Mechanical Assembly",
        "capacity": 1.0,
        "cost_per_hour": 90.0
    },
    {
        "code": "WC-04",
        "name": "Calibration & QA Testing",
        "capacity": 1.0,
        "cost_per_hour": 120.0
    }
]

"""
Components with default initial stock levels for the baseline 15-order scenario with deliberate shortages on COMP-04 (Motors) and COMP-08 (Thermal Cameras)
"""
COMPONENTS = [
    {
        "code": "COMP-01",
        "name": "Carbon Frame Light S1",
        "default_stock": 50.0,
        "cost": 250.0
    },
    {
        "code": "COMP-02",
        "name": "Carbon Frame Reinforced PRO",
        "default_stock": 40.0,
        "cost": 450.0
    },
    {
        "code": "COMP-03",
        "name": "Carbon Frame Heavy CARGO",
        "default_stock": 30.0,
        "cost": 800.0
    },
    {
        "code": "COMP-04",
        "name": "Brushless Motor BLDC",
        "default_stock": 65.0,
        "cost": 150.0
    },
    {
        "code": "COMP-05",
        "name": "Flight Controller PCB Standard",
        "default_stock": 100.0,
        "cost": 300.0
    },
    {
        "code": "COMP-06",
        "name": "GPS Navigation Module",
        "default_stock": 100.0,
        "cost": 200.0
    },
    {
        "code": "COMP-07",
        "name": "High-Capacity Battery Pack 6000mAh",
        "default_stock": 80.0,
        "cost": 350.0
    },
    {
        "code": "COMP-08",
        "name": "HD Thermal Camera",
        "default_stock": 4.0,
        "cost": 1500.0
    },
    {
        "code": "COMP-09",
        "name": "Standard Propeller Set",
        "default_stock": 100.0,
        "cost": 60.0
    },
    {
        "code": "COMP-10",
        "name": "Heavy-Duty Cargo Propeller Set",
        "default_stock": 50.0,
        "cost": 140.0
    }
]

FINISHED_GOODS = [
    {
        "code": "DRONE-S1", 
        "name": "Scout Drone S1 Standard",
        "price": 3200.0, 
        "cost": 1925.0
    },
    {
        "code": "DRONE-PRO", 
        "name": "Inspection Drone PRO Thermal",
        "price": 6500.0, 
        "cost": 4175.0
    },
    {
        "code": "DRONE-CARGO", 
        "name": "Heavy Transport Drone CARGO",
        "price": 9500.0, 
        "cost": 3677.0
    }
]

"""
Format:((Product_Code, Qty), (Operation_Name, Workstation_Code, Time))
"""
BOM_DEFINITIONS = {
    "DRONE-S1": {
        "components": [
            ("COMP-01", 1),
            ("COMP-04", 4), 
            ("COMP-05", 1), 
            ("COMP-06", 1), 
            ("COMP-07", 1), 
            ("COMP-09", 1)
        ],
        "operations": [
            ("Frame Prep S1", "WC-01", 15.0),
            ("Electronics Soldering S1", "WC-02", 30.0),
            ("Final Assembly S1", "WC-03", 20.0),
            ("Calibration & QA S1", "WC-04", 15.0)
        ]
    },
    "DRONE-PRO": {
        "components": [
            ("COMP-02", 1), 
            ("COMP-04", 4), 
            ("COMP-05", 1), 
            ("COMP-06", 2), 
            ("COMP-07", 1), 
            ("COMP-08", 1), 
            ("COMP-09", 1)
        ],
        "operations": [
            ("Frame Prep PRO", "WC-01", 25.0),
            ("Advanced SMT & Thermal Wiring", "WC-02", 60.0),
            ("Final Assembly PRO", "WC-03", 30.0),
            ("Thermal & Flight QA PRO", "WC-04", 35.0)
        ]
    },
    "DRONE-CARGO": {
        "components": [
            ("COMP-03", 1), 
            ("COMP-04", 8), 
            ("COMP-05", 1),
            ("COMP-06", 1), 
            ("COMP-07", 2), 
            ("COMP-10", 1)
        ],
        "operations": [
            ("Heavy CNC Frame Processing", "WC-01", 45.0),
            ("High-Power Electronics Assembly", "WC-02", 45.0),
            ("8-Motor Mechanical Assembly", "WC-03", 50.0),
            ("Heavy Payload Stress Test", "WC-04", 30.0)
        ]
    }
}

"""
Scenarios 1: 15 orders with deliberate planning anomalies
Format: (Product_Code, Qty, Start_Day_Offset, Deadline_Day_Offset, Priority ('0'=Normal, '1'=Urgent), Origin_Note)
"""
SCENARIO_15_ORDERS = [
    ("DRONE-S1",    2, 0, 1, "0", "SO-101: Standard Client"),
    ("DRONE-PRO",   1, 0, 1, "0", "SO-102: Standard Client"),

    ("DRONE-S1",    3, 1, 3, "0", "SO-103: Standard Client"),
    ("DRONE-CARGO", 2, 1, 14, "0", "INTERNAL-STOCK-01: Low Priority Warehouse Refill"),

    ("DRONE-PRO",   4, 2, 2, "0", "SO-104: Tight Deadline Client"),
    ("DRONE-PRO",   3, 2, 2, "0", "SO-105: Urgent Inspection Contract"),
    ("DRONE-CARGO", 2, 2, 15, "0", "INTERNAL-STOCK-02: Low Priority Stock Order"),

    ("DRONE-S1",    4, 3, 3, "0", "SO-106: Standard Client"),
    ("DRONE-CARGO", 2, 3, 4, "0", "SO-107: Logistics Partner"),
    ("DRONE-PRO",   1, 3, 5, "0", "SO-108: Survey Corp"),

    ("DRONE-S1",    2, 4, 2, "1", "VIP-SO-109: URGENT Rescue Dept"),
    ("DRONE-CARGO", 1, 4, 3, "1", "VIP-SO-110: URGENT Medical Transport"),
    ("DRONE-S1",    2, 4, 6, "0", "SO-111: Standard Client"),
    ("DRONE-S1",    3, 4, 20, "0", "INTERNAL-STOCK-03: Low Priority Buffer Stock"),
    ("DRONE-PRO",   1, 4, 5, "0", "SO-112: Standard Client"),
]