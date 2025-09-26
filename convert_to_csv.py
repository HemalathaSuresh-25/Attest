import os
import pandas as pd

STANDARDIZED_LOGS_PATH = "C:/Users/hemalatha/Desktop/attest-eda/data/standardized"
OUTPUT_CSV = "C:/Users/hemalatha/Desktop/attest-eda/data/attest_logs.csv"

def parse_dtmf_log_line(line):
    """Parse tab-separated dtmf logs."""
    line = line.strip()
    if not line:
        return None
    
    parts = line.split("\t")
    if len(parts) < 22:
        return None

    return {
        "id": parts[0],
        "dut_id": parts[2],
        "platform": parts[3],
        "version": parts[4],
        "admin": parts[7],
        "ip": parts[8],
        "start_time": parts[11],
        "end_time": parts[12],
        "log_file": parts[13],
        "pkt_file": parts[14],
        "error_code": parts[15],
        "status": parts[16],
        "message": parts[17],
        "test_suite": parts[21].split("/")[-1].replace(".tcl","")
    }

def parse_generic_log_line(line):
    """Parse pipe-separated or space-separated generic logs."""
    import re
    line = line.strip()
    if not line:
        return None

    # pipe-separated: 2025-09-22 10:30:01 | DUT1 | PTP_test_case | Pass | 12s
    match = re.match(r"([\d/-]+\s[\d:]+)\s*\|\s*(\w+)\s*\|\s*([\w_]+)\s*\|\s*(\w+)\s*\|\s*(\d+)s", line)
    if not match:
        # space-separated: 2025-09-22 10:30:01 DUT1 PTP_test_case Pass 12s
        match = re.match(r"([\d/-]+\s[\d:]+)\s+(\w+)\s+([\w_]+)\s+(\w+)\s+(\d+)s", line)
    if not match:
        return None

    timestamp, dut_id, test_case_id, status, exec_time = match.groups()
    return {
        "timestamp": timestamp,
        "dut_id": dut_id,
        "test_case_id": test_case_id,
        "status": status,
        "execution_time": int(exec_time)
    }

def extract_test_suite_from_path(file_path):
    """Extract test suite from the folder above the log file."""
    parts = file_path.replace("\\", "/").split("/")
    return parts[-2] if len(parts) >= 2 else "unknown_suite"

def convert_logs_to_csv(base_path, output_csv):
    all_rows = []

    for root, dirs, files in os.walk(base_path):
        for file in files:
            if file.endswith((".log", ".txt")):
                file_path = os.path.join(root, file)
                test_suite = extract_test_suite_from_path(file_path)
                
                with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                    for line in f:
                        parsed = None
                        # Use dtmf parser if file is dtmf
                        if "dtmf" in file.lower():
                            parsed = parse_dtmf_log_line(line)
                        if not parsed:
                            parsed = parse_generic_log_line(line)

                        if parsed:
                            parsed["test_suite"] = test_suite
                            parsed["log_file"] = file
                            all_rows.append(parsed)
                        else:
                            # Uncomment for debugging
                            # print(f"Skipped line: {line}")
                            pass

    if all_rows:
        df = pd.DataFrame(all_rows)

        # Convert timestamps to datetime if present
        for col in ["timestamp", "start_time", "end_time"]:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors="coerce")

        df.to_csv(output_csv, index=False)
        print(f"\nCSV generated successfully at: {output_csv}")
        print(f"Total rows parsed: {len(df)}")
    else:
        print("\nNo logs were parsed. Please check log formats or folder structure.\n")

if __name__ == "__main__":
    convert_logs_to_csv(STANDARDIZED_LOGS_PATH, OUTPUT_CSV)

