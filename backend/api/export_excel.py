"""
Excel export for UE Capability comparison reports.

Generates a single .xlsx workbook with:
  - One "Summary" sheet containing the three dashboard summary tables
  - One sheet per section for detailed comparison data
"""

import io
from datetime import datetime

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter


# ---------------------------------------------------------------------------
# Style constants
# ---------------------------------------------------------------------------
HEADER_FONT = Font(bold=True, color="FFFFFF", size=11)
HEADER_FILL = PatternFill(start_color="334155", end_color="334155", fill_type="solid")
SECTION_HEADER_FONT = Font(bold=True, size=12, color="1E293B")
PRESENT_FILL = PatternFill(start_color="DCFCE7", end_color="DCFCE7", fill_type="solid")
NOT_PRESENT_FILL = PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid")
NEW_FILL = PatternFill(start_color="FEF3C7", end_color="FEF3C7", fill_type="solid")
THIN_BORDER = Border(
    left=Side(style="thin"),
    right=Side(style="thin"),
    top=Side(style="thin"),
    bottom=Side(style="thin"),
)


def _auto_width(ws, min_width=10, max_width=50):
    """Auto-size columns based on content."""
    for col in ws.columns:
        max_len = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            if cell.value:
                max_len = max(max_len, len(str(cell.value)))
        ws.column_dimensions[col_letter].width = min(max(max_len + 2, min_width), max_width)


def _write_header_row(ws, row, headers):
    """Write a styled header row."""
    for col_idx, header in enumerate(headers, 1):
        cell = ws.cell(row=row, column=col_idx, value=header)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(horizontal="center")
        cell.border = THIN_BORDER


def _status_for_item(key, section_data):
    """Determine the status of an item key in a section."""
    both = set(section_data.get("both", []))
    only_ref = set(section_data.get("only_ref", []))
    only_dut = set(section_data.get("only_dut", []))

    if key in both:
        return "Present"
    elif key in only_ref:
        return "NotPresent"
    elif key in only_dut:
        return "New"
    return "Unknown"


def _status_fill(status):
    """Return the fill for a status string."""
    if status == "Present":
        return PRESENT_FILL
    elif status == "NotPresent":
        return NOT_PRESENT_FILL
    elif status == "New":
        return NEW_FILL
    return None


# ---------------------------------------------------------------------------
# Summary sheet
# ---------------------------------------------------------------------------
def _write_summary_sheet(ws, dashboard_summary):
    """Write the three dashboard summary tables stacked on the Summary sheet."""
    ws.title = "Summary"
    current_row = 1

    table_order = ["bands", "ca_combos", "ie_components"]

    for table_key in table_order:
        table = dashboard_summary.get(table_key, {})
        title = table.get("title", table_key)
        rows_data = table.get("rows", {})

        # Section header
        cell = ws.cell(row=current_row, column=1, value=title)
        cell.font = SECTION_HEADER_FONT
        current_row += 1

        # Column headers
        headers = ["Category", "Present", "NotPresent", "New"]
        _write_header_row(ws, current_row, headers)
        current_row += 1

        # Data rows
        for category, counts in rows_data.items():
            ws.cell(row=current_row, column=1, value=category).border = THIN_BORDER
            for col_idx, col_name in enumerate(["Present", "NotPresent", "New"], 2):
                cell = ws.cell(row=current_row, column=col_idx, value=counts.get(col_name, 0))
                cell.alignment = Alignment(horizontal="center")
                cell.border = THIN_BORDER
                fill = _status_fill(col_name)
                if fill and counts.get(col_name, 0) > 0:
                    cell.fill = fill
            current_row += 1

        current_row += 2  # blank rows between tables

    _auto_width(ws)


# ---------------------------------------------------------------------------
# Detail sheets
# ---------------------------------------------------------------------------
def _write_detail_sheet(ws, title, section_data, has_changes=False):
    """Write a detail sheet for a section (LTE Bands, NR Bands, etc.)."""
    ws.title = title
    
    if not section_data:
        ws.cell(row=1, column=1, value="No data")
        return
        
    # Write the item statuses
    headers = ["Key", "Status"]
    _write_header_row(ws, 1, headers)

    full = section_data.get("full", [])
    row_num = 2
    for item in full:
        key = item.get("key", "")
        status = _status_for_item(key, section_data)

        ws.cell(row=row_num, column=1, value=key).border = THIN_BORDER
        status_cell = ws.cell(row=row_num, column=2, value=status)
        status_cell.border = THIN_BORDER
        status_cell.alignment = Alignment(horizontal="center")
        fill = _status_fill(status)
        if fill:
            status_cell.fill = fill
        row_num += 1

    # Write field-level changes if any
    changed = section_data.get("changed", [])
    if has_changes and changed:
        row_num += 2
        ws.cell(row=row_num, column=1, value="Field-Level Changes").font = SECTION_HEADER_FONT
        row_num += 1
        
        change_headers = ["Band", "Field", "Reference", "DUT"]
        _write_header_row(ws, row_num, change_headers)
        row_num += 1
        
        for change in changed:
            ws.cell(row=row_num, column=1, value=str(change.get("band", ""))).border = THIN_BORDER
            ws.cell(row=row_num, column=2, value=str(change.get("field", ""))).border = THIN_BORDER
            ws.cell(row=row_num, column=3, value=str(change.get("ref", ""))).border = THIN_BORDER
            ws.cell(row=row_num, column=4, value=str(change.get("dut", ""))).border = THIN_BORDER
            row_num += 1

    _auto_width(ws)


# ---------------------------------------------------------------------------
# Formatters and specific sheet writers
# ---------------------------------------------------------------------------
def _val(x):
    if x is None: return None
    if isinstance(x, dict) and 'value' in x: return x['value']
    return x

def _fmt_scalar(x):
    v = _val(x)
    if v is None or v == '': return "-"
    if isinstance(v, list):
        return ", ".join(map(str, v)) if v else "-"
    return str(v)

MOD_LABELS = {
    "qam256": "256 QAM",
    "qam64": "64 QAM",
    "qam16": "16 QAM",
    "qpsk": "QPSK"
}

def _fmt_mod(m):
    v = _val(m)
    if v is None or v == '': return "-"
    return MOD_LABELS.get(str(v), str(v))

def _fmt_power_class(pc):
    if not pc: return "-"
    pc_str = str(pc)
    if pc_str.lower().startswith("pc"):
        return pc_str[2:]
    return pc_str

def _fmt_bandwidths_full(value):
    if isinstance(value, str): return value
    if not isinstance(value, list) or not value: return "-"
    lines = []
    for b in value:
        dl_list = b.get("bandwidthsDl")
        dl = ", ".join(map(str, dl_list)) if dl_list else "-"
        ul_list = b.get("bandwidthsUl")
        ul = ", ".join(map(str, ul_list)) if ul_list else "-"
        scs = b.get("scs", "")
        lines.append(f"{scs}kHz DL: {dl} / UL: {ul}")
    return " | ".join(lines)

REPORT_SENTINELS = {"(not present)", "(bandwidth signature not decoded)"}

def fmt_field_value(field, value):
    if isinstance(value, str) and value in REPORT_SENTINELS:
        return value
    if field == "bandwidths":
        return _fmt_bandwidths_full(value)
    if field in ("mimoDl", "mimoUl"):
        return _fmt_scalar(value)
    if field in ("modulationDl", "modulationUl"):
        return _fmt_mod(value)
    if field == "powerClass":
        return _fmt_power_class(value)
    
    if value is None: return "-"
    if value == "": return "(empty)"
    if isinstance(value, dict): return str(value)
    return str(value)

def is_noise(rv, dv):
    rp = rv != "(not present)"
    dp = dv != "(not present)"
    if not rp and dp and dv == "": return True
    if not dp and rp and rv == "": return True
    return False

def _write_bands_sheet(ws, title, section_data):
    """Write a bands detail sheet with ALL fields and side-by-side comparison."""
    ws.title = title
    if not section_data:
        ws.cell(row=1, column=1, value="No data")
        return

    full = section_data.get("full", [])
    if not full:
        ws.cell(row=1, column=1, value="No entries")
        return

    base_fields = ["mimoDl", "mimoUl", "modulationDl", "modulationUl", "powerClass", "maxUplinkDutyCycle"]
    has_bandwidths = False
    extras_keys = set()
    
    for item in full:
        for side in ("ref", "dut"):
            entry = item.get(side)
            if entry:
                if "bandwidths" in entry:
                    has_bandwidths = True
                ext = entry.get("extras", {})
                extras_keys.update(ext.keys())
    
    sorted_extras = sorted(list(extras_keys))
    fields_to_render = base_fields.copy()
    if has_bandwidths:
        fields_to_render.append("bandwidths")
    fields_to_render.extend([f"extras.{k}" for k in sorted_extras])
    
    headers = ["Band", "Status"]
    for f in fields_to_render:
        headers.append(f"{f} (REF)")
        headers.append(f"{f} (DUT)")
        headers.append(f"{f} (Match)")
        
    _write_header_row(ws, 1, headers)
    
    row_num = 2
    for item in full:
        key = item.get("key", "")
        status = _status_for_item(key, section_data)
        
        ws.cell(row=row_num, column=1, value=str(key)).border = THIN_BORDER
        status_cell = ws.cell(row=row_num, column=2, value=status)
        status_cell.border = THIN_BORDER
        status_cell.alignment = Alignment(horizontal="center")
        fill = _status_fill(status)
        if fill:
            status_cell.fill = fill
            
        col_idx = 3
        ref_entry = item.get("ref") or {}
        dut_entry = item.get("dut") or {}
        
        for f in fields_to_render:
            if f.startswith("extras."):
                ekey = f[len("extras."):]
                if not ref_entry or "extras" not in ref_entry or ekey not in ref_entry["extras"]:
                    ref_val_raw = "(not present)"
                else:
                    ref_val_raw = ref_entry["extras"][ekey]
                    
                if not dut_entry or "extras" not in dut_entry or ekey not in dut_entry["extras"]:
                    dut_val_raw = "(not present)"
                else:
                    dut_val_raw = dut_entry["extras"][ekey]
            else:
                if not ref_entry or f not in ref_entry:
                    ref_val_raw = "(not present)"
                else:
                    ref_val_raw = ref_entry.get(f, "(not present)")
                    
                if not dut_entry or f not in dut_entry:
                    dut_val_raw = "(not present)"
                else:
                    dut_val_raw = dut_entry.get(f, "(not present)")

            ref_formatted = fmt_field_value(f, ref_val_raw)
            dut_formatted = fmt_field_value(f, dut_val_raw)
            
            match_status = "Yes" if ref_val_raw == dut_val_raw else "No"
            if match_status == "No" and is_noise(ref_val_raw, dut_val_raw):
                match_status = "Yes"

            c_ref = ws.cell(row=row_num, column=col_idx, value=ref_formatted)
            c_dut = ws.cell(row=row_num, column=col_idx+1, value=dut_formatted)
            c_match = ws.cell(row=row_num, column=col_idx+2, value=match_status)
            
            c_ref.border = THIN_BORDER
            c_dut.border = THIN_BORDER
            c_match.border = THIN_BORDER
            c_match.alignment = Alignment(horizontal="center")
            
            if match_status == "No":
                c_match.fill = NOT_PRESENT_FILL
            else:
                c_match.fill = PRESENT_FILL
                
            col_idx += 3
            
        row_num += 1

    _auto_width(ws)


def _write_ie_sheet(ws, title, section_data):
    """Write an IE Components detail sheet with exactly one row per IE key."""
    ws.title = title
    if not section_data:
        ws.cell(row=1, column=1, value="No data")
        return

    full = section_data.get("full", [])
    if not full:
        ws.cell(row=1, column=1, value="No entries")
        return

    headers = ["Key", "Status", "Reference Value", "DUT Value"]
    _write_header_row(ws, 1, headers)

    row_num = 2
    for item in full:
        key = item.get("key", "")
        status = _status_for_item(key, section_data)

        # Key
        ws.cell(row=row_num, column=1, value=str(key)).border = THIN_BORDER

        # Status
        status_cell = ws.cell(row=row_num, column=2, value=status)
        status_cell.border = THIN_BORDER
        status_cell.alignment = Alignment(horizontal="center")
        fill = _status_fill(status)
        if fill:
            status_cell.fill = fill

        # Reference Value
        ref_obj = item.get("ref")
        if isinstance(ref_obj, dict) and key in ref_obj:
            ref_val = ref_obj[key]
        else:
            ref_val = "(not present)"

        # DUT Value
        dut_obj = item.get("dut")
        if isinstance(dut_obj, dict) and key in dut_obj:
            dut_val = dut_obj[key]
        else:
            dut_val = "(not present)"

        c_ref = ws.cell(row=row_num, column=3, value=fmt_field_value("ie", ref_val))
        c_dut = ws.cell(row=row_num, column=4, value=fmt_field_value("ie", dut_val))
        c_ref.border = THIN_BORDER
        c_dut.border = THIN_BORDER

        row_num += 1

    _auto_width(ws)


def _write_ca_detail_sheet(ws, title, section_data, has_changes=False):
    ws.title = title
    if not section_data:
        ws.cell(row=1, column=1, value="No data")
        return

    full = section_data.get("full", [])
    if not full:
        ws.cell(row=1, column=1, value="No entries")
        return

    headers = [
        "Combo", "Status", "Component Bands", "DL Bandwidth Class", "UL Bandwidth Class",
        "DL MIMO", "UL MIMO", "DL QAM", "UL QAM"
    ]
    _write_header_row(ws, 1, headers)

    row_num = 2
    for item in full:
        key = item.get("key", "")
        status = _status_for_item(key, section_data)
        
        ws.cell(row=row_num, column=1, value=str(key)).border = THIN_BORDER
        status_cell = ws.cell(row=row_num, column=2, value=status)
        status_cell.border = THIN_BORDER
        status_cell.alignment = Alignment(horizontal="center")
        fill = _status_fill(status)
        if fill:
            status_cell.fill = fill
            
        entry = item.get("dut")
        if not entry:
            entry = item.get("ref")
            
        if entry and "components" in entry:
            comps = entry["components"]
            bands = []
            dl_bw, ul_bw = [], []
            dl_mimo, ul_mimo = [], []
            dl_qam, ul_qam = [], []
            
            for c in comps:
                bands.append(str(c.get("band", "-")))
                dl_bw.append(str(c.get("bwClassDl", "-")))
                ul_bw.append(str(c.get("bwClassUl", "-")))
                dl_mimo.append(_fmt_scalar(c.get("mimoDl")))
                ul_mimo.append(_fmt_scalar(c.get("mimoUl")))
                dl_qam.append(_fmt_mod(c.get("modulationDl")))
                ul_qam.append(_fmt_mod(c.get("modulationUl")))
                
            ws.cell(row=row_num, column=3, value=", ".join(bands)).border = THIN_BORDER
            ws.cell(row=row_num, column=4, value=" + ".join(dl_bw)).border = THIN_BORDER
            ws.cell(row=row_num, column=5, value=" + ".join(ul_bw)).border = THIN_BORDER
            ws.cell(row=row_num, column=6, value=" + ".join(dl_mimo)).border = THIN_BORDER
            ws.cell(row=row_num, column=7, value=" + ".join(ul_mimo)).border = THIN_BORDER
            ws.cell(row=row_num, column=8, value=" + ".join(dl_qam)).border = THIN_BORDER
            ws.cell(row=row_num, column=9, value=" + ".join(ul_qam)).border = THIN_BORDER
        else:
            for col in range(3, 10):
                ws.cell(row=row_num, column=col, value="-").border = THIN_BORDER
                
        row_num += 1

    _auto_width(ws)


def _write_endc_detail_sheet(ws, title, section_data, has_changes=False):
    ws.title = title
    if not section_data:
        ws.cell(row=1, column=1, value="No data")
        return

    full = section_data.get("full", [])
    if not full:
        ws.cell(row=1, column=1, value="No entries")
        return

    headers = [
        "Combo", "Status",
        "LTE Bands", "LTE DL BW Class", "LTE UL BW Class", "LTE DL MIMO", "LTE UL MIMO", "LTE DL QAM", "LTE UL QAM",
        "NR Bands", "NR DL BW Class", "NR UL BW Class", "NR DL MIMO", "NR UL MIMO", "NR DL QAM", "NR UL QAM"
    ]
    _write_header_row(ws, 1, headers)

    row_num = 2
    for item in full:
        key = item.get("key", "")
        status = _status_for_item(key, section_data)
        
        ws.cell(row=row_num, column=1, value=str(key)).border = THIN_BORDER
        status_cell = ws.cell(row=row_num, column=2, value=status)
        status_cell.border = THIN_BORDER
        status_cell.alignment = Alignment(horizontal="center")
        fill = _status_fill(status)
        if fill:
            status_cell.fill = fill
            
        entry = item.get("dut")
        if not entry:
            entry = item.get("ref")
            
        def _get_comp_strs(comps):
            if not comps:
                return ["-"] * 7
            bands, dl_bw, ul_bw, dl_mimo, ul_mimo, dl_qam, ul_qam = [], [], [], [], [], [], []
            for c in comps:
                bands.append(str(c.get("band", "-")))
                dl_bw.append(str(c.get("bwClassDl", "-")))
                ul_bw.append(str(c.get("bwClassUl", "-")))
                dl_mimo.append(_fmt_scalar(c.get("mimoDl")))
                ul_mimo.append(_fmt_scalar(c.get("mimoUl")))
                dl_qam.append(_fmt_mod(c.get("modulationDl")))
                ul_qam.append(_fmt_mod(c.get("modulationUl")))
            return [
                ", ".join(bands), " + ".join(dl_bw), " + ".join(ul_bw),
                " + ".join(dl_mimo), " + ".join(ul_mimo), " + ".join(dl_qam), " + ".join(ul_qam)
            ]

        if entry:
            lte_strs = _get_comp_strs(entry.get("componentsLte", []))
            nr_strs = _get_comp_strs(entry.get("componentsNr", []))
            for i, val in enumerate(lte_strs):
                ws.cell(row=row_num, column=3+i, value=val).border = THIN_BORDER
            for i, val in enumerate(nr_strs):
                ws.cell(row=row_num, column=10+i, value=val).border = THIN_BORDER
        else:
            for col in range(3, 17):
                ws.cell(row=row_num, column=col, value="-").border = THIN_BORDER
                
        row_num += 1

    _auto_width(ws)


# ---------------------------------------------------------------------------
# Main export function
# ---------------------------------------------------------------------------
def generate_excel_report(comparison_data):
    """Generate a complete .xlsx workbook from comparison data.

    Args:
        comparison_data: The comparison report dict from compare_devices.compare()

    Returns:
        bytes: The .xlsx file content as bytes
    """
    wb = Workbook()

    # 1. Summary sheet (first sheet)
    ws_summary = wb.active
    dashboard_summary = comparison_data.get("dashboard_summary", {})
    _write_summary_sheet(ws_summary, dashboard_summary)

    # 2. Detail sheets
    sheet_configs = [
        ("LTE Bands", "lteBands", "bands"),
        ("NR Bands", "nrBands", "bands"),
        ("NR NSA Bands", "nrNsaBandsEutra", "bands"),
        ("LTE CA", "lteca", "combo"),
        ("NR CA", "nrca", "combo"),
        ("EN-DC", "endc", "combo"),
        ("IE Components NR", "NR_IEComponents", "ie"),
        ("IE Components EUTRANR", "EUTRA_NR_IEComponents", "ie"),
        ("IE Components EUTRA", "EUTRA_IEComponents", "ie"),
    ]

    for sheet_title, section_key, sheet_type in sheet_configs:
        section_data = comparison_data.get(section_key)
        if section_data:
            ws = wb.create_sheet()
            if sheet_type == "bands":
                _write_bands_sheet(ws, sheet_title, section_data)
            elif sheet_type == "ie":
                _write_ie_sheet(ws, sheet_title, section_data)
            elif section_key in ("lteca", "nrca"):
                _write_ca_detail_sheet(ws, sheet_title, section_data)
            elif section_key == "endc":
                _write_endc_detail_sheet(ws, sheet_title, section_data)
            else:
                _write_detail_sheet(ws, sheet_title, section_data, has_changes=False)

    # Write to bytes
    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()


def make_export_filename():
    """Generate a timestamped filename for the export."""
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"capability_comparison_{ts}.xlsx"
