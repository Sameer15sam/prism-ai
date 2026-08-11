import sys
import json
from pathlib import Path

# Adjust path to import src modules
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from compare_devices import compare

def main():
    # Use dummy dictionaries to represent reference and dut device JSONs
    ref_json = {
        "capabilitiesList": [
            {
                "nrBands": [{"band": 78, "mimoDl": {"type": "single", "value": 4}}, {"band": 1, "mimoDl": {"type": "single", "value": 4}}],
                "lteBands": [{"band": 3}],
                "nrca": [{"components": [{"band": 78}, {"band": 1}]}],
                "lteca": [],
                "endc": [],
                "NR_IEComponents": {"nr_test_field": [{"name": "supported", "value": True}]},
                "EUTRA_NR_IEComponents": {},
                "EUTRA_IEComponents": {}
            }
        ]
    }
    
    dut_json = {
        "capabilitiesList": [
            {
                "nrBands": [{"band": 78, "mimoDl": {"type": "single", "value": 2}}, {"band": 3}],
                "lteBands": [{"band": 3}, {"band": 7}],
                "nrca": [],
                "lteca": [],
                "endc": [],
                "NR_IEComponents": {"nr_test_field": [{"name": "supported", "value": False}], "new_field": True},
                "EUTRA_NR_IEComponents": {},
                "EUTRA_IEComponents": {}
            }
        ]
    }
        
    report = compare(ref_json, dut_json)
    
    # Print the new dashboard_summary
    print("DASHBOARD SUMMARY:")
    print(json.dumps(report.get("dashboard_summary"), indent=2))

if __name__ == "__main__":
    main()
