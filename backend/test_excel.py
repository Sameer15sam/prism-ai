import sys
import json
from pathlib import Path
from pprint import pprint

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from compare_devices import compare
from export_excel import generate_excel_report

def main():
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
    
    # Try generating Excel
    try:
        excel_bytes = generate_excel_report(report)
        print(f"Success! Excel file generated with size {len(excel_bytes)} bytes")
    except Exception as e:
        print(f"Error generating Excel: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
