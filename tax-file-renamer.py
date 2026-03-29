#!/usr/bin/env python3

import argparse
import glob
import os
import shutil
from pathlib import Path

ALLOWED_EXTENSIONS = {'.pdf'}
SKIP_FILES = {'.DS_Store', 'Thumbs.db', 'desktop.ini', '.localized'}

# Define naming patterns with required fields
NAMING_PATTERNS = {
    "W-2": {
        "format": "W-2({first_name})({company})",
        "fields": ["first_name", "company"]
    },
    "SSA-1099": {
        "format": "SSA-1099({first_name})",
        "fields": ["first_name"]
    },
    "W-2G": {
        "format": "W-2G({first_name})({company})",
        "fields": ["first_name", "company"]
    },
    "1099-C": {
        "format": "1099-C({first_name})({company})",
        "fields": ["first_name", "company"]
    },
    "1099-SA": {
        "format": "1099-SA({first_name})({last4_ssn})",
        "fields": ["first_name", "last4_ssn"]
    },
    "1099-G": {
        "format": "1099-G({first_name})({last4_ssn})",
        "fields": ["first_name", "last4_ssn"]
    },
    "1098-E": {
        "format": "1098-E({first_name})({last4_ssn})",
        "fields": ["first_name", "last4_ssn"]
    },
    "1098-T": {
        "format": "1098-T({first_name})({last4_ssn})",
        "fields": ["first_name", "last4_ssn"]
    },
    "5498": {
        "format": "5498({first_name})({last4_ssn})",
        "fields": ["first_name", "last4_ssn"]
    },
    "3921": {
        "format": "3921({first_name})({last4_ssn})",
        "fields": ["first_name", "last4_ssn"]
    },
    "3922": {
        "format": "3922({first_name})({last4_ssn})",
        "fields": ["first_name", "last4_ssn"]
    },
    "1095-A": {"format": "1095A", "fields": []},
    "1095-B": {"format": "1095B", "fields": []},
    "1095-C": {"format": "1095C", "fields": []},
    "1099-INT": {
        "format": "1099-INT({last4_ssn})(x{last4_acct})({institution})",
        "fields": ["last4_ssn", "last4_acct", "institution"]
    },
    "1099-DIV": {
        "format": "1099-DIV({last4_ssn})(x{last4_acct})({institution})",
        "fields": ["last4_ssn", "last4_acct", "institution"]
    },
    "1099-B": {
        "format": "1099-B({last4_ssn})(x{last4_acct})({institution})",
        "fields": ["last4_ssn", "last4_acct", "institution"]
    },
    "1099-CON": {
        "format": "1099-CON({last4_ssn})(x{last4_acct})({institution})",
        "fields": ["last4_ssn", "last4_acct", "institution"]
    },
    "1099-R": {
        "format": "1099-R({last4_ssn})(x{last4_acct})({institution})",
        "fields": ["last4_ssn", "last4_acct", "institution"]
    },
    "K-1": {
        "format": "{k1_type} K-1({last4_ssn})({company})",
        "fields": ["k1_type", "last4_ssn", "company"]
    },
    "1099-NEC": {
        "format": "1099-NEC({name})({last4_ssn})({company})",
        "fields": ["name", "last4_ssn", "company"]
    },
    "1099-MISC": {
        "format": "1099-MISC({name})({last4_ssn})({company})",
        "fields": ["name", "last4_ssn", "company"]
    },
    "1099-K": {
        "format": "1099-K({name})({last4_ssn})({company})",
        "fields": ["name", "last4_ssn", "company"]
    },
    "1099-S": {
        "format": "1099-S({property_address})({first_name})({last4_ssn})",
        "fields": ["property_address", "first_name", "last4_ssn"]
    },
    "1098-I": {
        "format": "1098-I({property_name})({first_name})({last4_ssn})",
        "fields": ["property_name", "first_name", "last4_ssn"]
    },
}

FIELD_PROMPTS = {
    "first_name": "Enter first name: ",
    "company": "Enter company/payer name: ",
    "last4_ssn": "Enter last 4 digits of SSN/Tax ID: ",
    "last4_acct": "Enter last 4 digits of account number: ",
    "institution": "Enter financial institution name: ",
    "k1_type": "Enter K-1 type (1065/1120S/1041): ",
    "name": "Enter first name or business name: ",
    "property_address": "Enter property address: ",
    "property_name": "Enter property name: ",
}

REMEMBERED_FIELDS = {}


def should_skip_file(file_path, allowed_ext=ALLOWED_EXTENSIONS):
    """Check if file should be skipped. Returns (skip: bool, reason: str)."""
    name = os.path.basename(file_path)
    if name in SKIP_FILES:
        return True, "system file"
    ext = Path(file_path).suffix.lower()
    if ext not in allowed_ext:
        return True, f"unsupported extension '{ext}'"
    return False, ""


def get_user_input(field_name):
    prompt = FIELD_PROMPTS.get(field_name, f"Enter {field_name}: ")

    if field_name in REMEMBERED_FIELDS:
        remembered = REMEMBERED_FIELDS[field_name]
        value = input(f"{prompt}[{remembered}]: ").strip()
        if not value:
            value = remembered
    else:
        value = input(prompt).strip()

    if field_name in ("last4_acct", "last4_ssn"):
        value = value[-4:] if len(value) > 4 else value

    if field_name in ("first_name", "last4_ssn", "name"):
        REMEMBERED_FIELDS[field_name] = value

    return value


def detect_form_type(filename):
    name = filename.upper()

    form_patterns = [
        ("SSA-1099", ["SSA-1099", "SSA1099"]),
        ("W-2G", ["W-2G", "W2G"]),
        ("1099-INT", ["1099-INT", "1099INT"]),
        ("1099-DIV", ["1099-DIV", "1099DIV"]),
        ("1099-B", ["1099-B", "1099B"]),
        ("1099-CON", ["1099-CON", "1099CON"]),
        ("1099-R", ["1099-R", "1099R"]),
        ("1099-NEC", ["1099-NEC", "1099NEC"]),
        ("1099-MISC", ["1099-MISC", "1099MISC"]),
        ("1099-K", ["1099-K", "1099K"]),
        ("1099-SA", ["1099-SA", "1099SA"]),
        ("1099-S", ["1099-S", "1099S"]),
        ("1099-G", ["1099-G", "1099G"]),
        ("1099-C", ["1099-C", "1099C"]),
        ("1098-T", ["1098-T", "1098T"]),
        ("1098-E", ["1098-E", "1098E"]),
        ("1098-I", ["1098-I", "1098I"]),
        ("1095-A", ["1095-A", "1095A"]),
        ("1095-B", ["1095-B", "1095B"]),
        ("1095-C", ["1095-C", "1095C"]),
        ("K-1", ["K-1", "K1"]),
        ("W-2", ["W-2", "W2"]),
        ("5498", ["5498"]),
        ("3921", ["3921"]),
        ("3922", ["3922"]),
    ]

    for form_type, patterns in form_patterns:
        for pattern in patterns:
            if pattern in name:
                return form_type

    return None


def parse_basename(filename):
    import re
    name = Path(filename).stem

    for form_type, pattern_info in NAMING_PATTERNS.items():
        format_str = pattern_info["format"]

        regex_str = "^"

        if pattern_info["fields"]:
            regex_str += "(CORRECTED |AMENDED )?"

        escaped_format = re.escape(format_str)

        for field in pattern_info["fields"]:
            escaped_format = escaped_format.replace(
                re.escape("(") + re.escape(f"{{{field}}}") + re.escape(")"),
                r"\(([^)]+)\)"
            )

        regex_str += escaped_format
        regex_str += r"(-\d+)?$"

        match = re.match(regex_str, name)
        if match:
            values = {}
            if pattern_info["fields"]:
                groups = match.groups()
                # Group 0 is always the optional prefix (CORRECTED |AMENDED )
                # Field values start at index 1
                # Take exactly N field values (where N = number of fields)
                field_values = list(groups[1:1 + len(pattern_info["fields"])])
                # Pad with None if we don't have enough values
                while len(field_values) < len(pattern_info["fields"]):
                    field_values.append(None)
                for field_name, field_value in zip(pattern_info["fields"],
                                                   field_values):
                    values[field_name] = field_value
            return True, form_type, values

    return False, None, {}


def get_file_extension(filename):
    return Path(filename).suffix


def expand_file_paths(path_spec, allowed_ext=ALLOWED_EXTENSIONS):
    path_spec = path_spec.strip('"\'')
    expanded = os.path.expanduser(path_spec)

    files = []
    if os.path.isdir(expanded):
        files = [f for f in Path(expanded).iterdir() if f.is_file()]
    else:
        matches = glob.glob(expanded)
        if matches:
            files = [Path(m) for m in matches if os.path.isfile(m)]
        elif os.path.isfile(expanded):
            files = [Path(expanded)]

    if not files:
        return []

    valid_files = []
    for file_path in files:
        skip, reason = should_skip_file(file_path, allowed_ext)
        if skip:
            print(f"Skipped: {file_path.name} ({reason})")
        else:
            valid_files.append(file_path)

    return valid_files


def display_form_types():
    print("\nAvailable form types:")
    for i, form_type in enumerate(sorted(NAMING_PATTERNS.keys()), 1):
        print(f"  {i}. {form_type}")


def build_new_filename(form_type, values, extension, duplicate_num=None,
                       is_corrected=False, is_amended=False):
    pattern_info = NAMING_PATTERNS[form_type]
    new_name = pattern_info["format"].format(**values)

    # Add prefix for corrected or amended
    prefix = ""
    if is_corrected:
        prefix = "CORRECTED "
    elif is_amended:
        prefix = "AMENDED "

    # Add duplicate number if needed
    if duplicate_num and duplicate_num > 0:
        new_name = f"{new_name}-{duplicate_num}"

    return f"{prefix}{new_name}{extension}"


def rename_file(original_path, new_filename, output_dir=None,
                move_original=False):
    if move_original:
        directory = os.path.dirname(original_path)
        new_path = os.path.join(directory, new_filename)
    else:
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
            new_path = os.path.join(output_dir, new_filename)
        else:
            new_path = os.path.join(".", new_filename)

    if os.path.exists(new_path):
        print(f"Error: File already exists at {new_path}")
        return False

    if move_original:
        shutil.move(original_path, new_path)
    else:
        shutil.copy2(original_path, new_path)

    print(f"Success: {'Moved' if move_original else 'Copied'} to '{new_path}'")
    return True


def parse_args():
    parser = argparse.ArgumentParser(
        description="Tax Document File Renamer",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s
  %(prog)s -f document.pdf
  %(prog)s -f "/path/to/tax-docs/*.pdf"
  %(prog)s -f /path/to/tax-docs/ -o ./renamed/
  %(prog)s -f document.pdf --move

Supported form types:
  W-2, SSA-1099, W-2G, 1099-C, 1099-SA, 1099-G, 1098-E, 1098-T,
  5498, 3921, 3922, 1095-A, 1095-B, 1095-C, 1099-INT, 1099-DIV,
  1099-B, 1099-CON, 1099-R, K-1, 1099-NEC, 1099-MISC, 1099-K,
  1099-S, 1098-I
""")
    parser.add_argument(
        "--file", "-f",
        action="append",
        dest="files",
        help="Path to file, glob pattern, or directory "
             "(can be specified multiple times)"
    )
    parser.add_argument(
        "--output", "-o",
        default="./output/",
        help="Output directory for renamed files (default: ./output/)"
    )
    parser.add_argument(
        "--move",
        action="store_true",
        help="Rename/move original files instead of copying"
    )
    parser.add_argument(
        "--ext",
        help="Additional extensions to allow (comma-separated, "
             "e.g., 'docx,txt')"
    )
    return parser.parse_args()


def process_file(file_path, output_dir=None, move_original=False):
    file_path = str(file_path)

    if not os.path.isfile(file_path):
        print(f"Error: File not found at \'{file_path}\'")
        return False

    matches, form_type, values = parse_basename(os.path.basename(file_path))

    if matches:
        print(f"File already properly named as {form_type}")

        REMEMBERED_FIELDS.update(values)

        new_filename = os.path.basename(file_path)

        original_name = os.path.basename(file_path)
        print(f"Filename: {original_name}")

        if move_original:
            if output_dir:
                os.makedirs(output_dir, exist_ok=True)
                new_path = os.path.join(output_dir, new_filename)
            else:
                directory = os.path.dirname(file_path)
                new_path = os.path.join(directory, new_filename)

            if new_path == file_path:
                print("File is already in correct location.")
                return True

            if os.path.exists(new_path):
                print(f"Error: File already exists at {new_path}")
                return False

            action = "Move"
        else:
            if output_dir:
                os.makedirs(output_dir, exist_ok=True)
                new_path = os.path.join(output_dir, new_filename)
            else:
                new_path = os.path.join(".", new_filename)

            if os.path.exists(new_path):
                print(f"Error: File already exists at {new_path}")
                return False

            action = "Copy"

        confirm = input(f"\n{action} file? (y/n) [y]: ").strip().lower()
        if confirm != 'n':
            if move_original:
                shutil.move(file_path, new_path)
            else:
                shutil.copy2(file_path, new_path)
            print(f"Success: {action}d to '{new_path}'")
            return True
        return False

    detected_type = detect_form_type(os.path.basename(file_path))

    display_form_types()

    if detected_type:
        form_choice = input(
            f"\nSelect form type (number or name) [{detected_type}]: ").strip()
        if not form_choice:
            form_choice = detected_type
    else:
        form_choice = input("\nSelect form type (number or name): ").strip()

    try:
        form_type = sorted(NAMING_PATTERNS.keys())[int(form_choice) - 1]
    except (ValueError, IndexError):
        if form_choice in NAMING_PATTERNS:
            form_type = form_choice
        else:
            print("Invalid selection. Please try again.")
            return False

    values = {}
    pattern_info = NAMING_PATTERNS[form_type]

    print(f"\nForm type: {form_type}")
    print("Please provide the following information:")

    for field in pattern_info["fields"]:
        values[field] = get_user_input(field)

    is_corrected = False
    is_amended = False

    status = input(
        "\nIs this file (N)ormal, (C)orrected, or (A)mended? "
        "[N]: ").strip().upper()
    if status == 'C':
        is_corrected = True
    elif status == 'A':
        is_amended = True

    duplicate_num = None
    add_duplicate = input(
        "Is this a duplicate file? (y/n) [n]: ").strip().lower()
    if add_duplicate == 'y':
        dup_num = input("Enter duplicate number (e.g., 1, 2, 3): ").strip()
        try:
            duplicate_num = int(dup_num)
        except ValueError:
            duplicate_num = None

    extension = get_file_extension(file_path)
    new_filename = build_new_filename(
        form_type, values, extension,
        duplicate_num=duplicate_num,
        is_corrected=is_corrected,
        is_amended=is_amended
    )

    original_name = os.path.basename(file_path)
    print(f"\nOriginal: {original_name}")
    print(f"New name: {new_filename}")

    action = "Move" if move_original else "Copy"
    confirm = input(f"\n{action} file? (y/n) [y]: ").strip().lower()
    if confirm != 'n':
        return rename_file(file_path, new_filename,
                           output_dir=output_dir,
                           move_original=move_original)
    return False


def main():
    args = parse_args()
    print("=" * 60)
    print("    Tax Document File Renamer")
    print("=" * 60)

    mode = "MOVE" if args.move else "COPY"
    print(f"\nMode: {mode} | Output: {args.output}")

    allowed_ext = set(ALLOWED_EXTENSIONS)
    if args.ext:
        for ext in args.ext.split(','):
            ext = ext.strip()
            if ext and not ext.startswith('.'):
                ext = '.' + ext
            if ext:
                allowed_ext.add(ext.lower())

    file_queue = []

    if args.files:
        for path_spec in args.files:
            file_queue.extend(expand_file_paths(path_spec, allowed_ext))

        if not file_queue:
            print("No files found matching the specified paths.")
            return

        print(f"\nFound {len(file_queue)} file(s) to process.")

    while True:
        if file_queue:
            file_path = file_queue.pop(0)
            print(f"\nProcessing: {file_path.resolve()}")
            process_file(file_path, output_dir=args.output,
                         move_original=args.move)

            if file_queue:
                cont = input(
                    f"\nProcess next file? ({len(file_queue)} remaining) "
                    "(y/n) [y]: ").strip().lower()
                if cont == 'n':
                    print(f"Remaining files: {len(file_queue)}")
                    break
            else:
                print("\nAll files processed.")
                break
        else:
            print("\nEnter the path to the file you want to rename "
                  "(or 'q' to quit):")
            file_path = input("File path: ").strip()

            if file_path.lower() == 'q':
                print("Goodbye!")
                break

            expanded = expand_file_paths(file_path, allowed_ext)
            if len(expanded) > 1:
                file_queue.extend(expanded[1:])
                print(
                    f"\nAdded {len(expanded) - 1} additional "
                    "file(s) to queue.")

            if expanded:
                print(f"\nProcessing: {expanded[0].resolve()}")
                process_file(
                    expanded[0], output_dir=args.output,
                    move_original=args.move)
            else:
                print(f"Error: No files found at '{file_path}'")

        if not file_queue:
            action = "move" if args.move else "copy"
            cont = input(
                f"\n{action.title()} another file? (y/n) [y]: "
            ).strip().lower()
            if cont == 'n':
                print("Goodbye!")
                break


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\n\nGoodbye!")
