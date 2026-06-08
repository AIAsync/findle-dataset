#!/usr/bin/env python3
import os
import sys
import json
import time
import argparse
import jsonschema
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# Terminal colors
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
RESET = "\033[0m"
BOLD = "\033[1m"

def print_err(msg):
    print(f"{RED}{msg}{RESET}", file=sys.stderr)

def print_ok(msg):
    print(f"{GREEN}{msg}{RESET}")

def print_warn(msg):
    print(f"{YELLOW}{msg}{RESET}")

def print_info(msg):
    print(f"{CYAN}{msg}{RESET}")

class DatasetValidator:
    def __init__(self, dataset_dir, schema_path):
        self.dataset_dir = os.path.abspath(dataset_dir)
        self.schema_path = os.path.abspath(schema_path)
        self.schema_cache = {}
        self.last_valid_content = {}
        
        # Verify schema path exists
        if not os.path.exists(self.schema_path):
            print_err(f"Schema manzili topilmadi: {self.schema_path}")
            sys.exit(1)
        
        print_info(f"JSON Schema manzili sozlandi: {os.path.basename(self.schema_path)}")

    def get_schema(self, filename):
        """Loads and returns schema for a specific file, caching it."""
        if filename in self.schema_cache:
            return self.schema_cache[filename]

        schema = None
        if os.path.isdir(self.schema_path):
            file_schema_path = os.path.join(self.schema_path, filename)
            if os.path.exists(file_schema_path):
                try:
                    with open(file_schema_path, 'r', encoding='utf-8') as f:
                        content = f.read().strip()
                    if content:
                        schema = json.loads(content)
                        if schema:  # not empty dict/list
                            jsonschema.Draft7Validator.check_schema(schema)
                except Exception as e:
                    print_err(f"Schema yuklashda xatolik ({filename}): {e}")
        else:
            if os.path.exists(self.schema_path):
                try:
                    with open(self.schema_path, 'r', encoding='utf-8') as f:
                        content = f.read().strip()
                    if content:
                        schema = json.loads(content)
                        if schema:
                            jsonschema.Draft7Validator.check_schema(schema)
                except Exception as e:
                    print_err(f"Schema yuklashda xatolik: {e}")

        self.schema_cache[filename] = schema
        return schema

    def validate_content(self, content, filename):
        """Validates JSON content for syntax and schema compliance.
        Returns: (is_valid, error_message)
        """
        # 1. Syntax check
        try:
            data = json.loads(content)
        except json.JSONDecodeError as e:
            lines = content.splitlines()
            line_no = e.lineno
            col_no = e.colno
            err_msg = f"{BOLD}Sintaksis Xato:{RESET} {e.msg} ({filename}:{line_no}:{col_no})\n"
            if 0 < line_no <= len(lines):
                err_msg += f"  Qator {line_no}: {lines[line_no-1]}\n"
                err_msg += "  " + " " * (len(f"Qator {line_no}: ") + col_no - 1) + "^"
            return False, err_msg

        # 2. Schema check
        schema = self.get_schema(filename)
        if not schema:
            return True, ""  # If schema doesn't exist or is empty, skip schema check but keep syntax check

        try:
            jsonschema.validate(instance=data, schema=schema)
        except jsonschema.ValidationError as e:
            path = " -> ".join(str(p) for p in e.absolute_path)
            path_str = f" [Joylashuv: {path}]" if path else ""
            err_msg = f"{BOLD}Schema Xatosi{path_str}:{RESET} {e.message}\n"
            err_msg += f"  Qoida: {e.validator} -> {json.dumps(e.validator_value)}\n"
            if e.instance is not None:
                err_msg += f"  Noto'g'ri qiymat: {json.dumps(e.instance, indent=2)}"
            return False, err_msg

        return True, ""

    def initialize_file_caches(self):
        """Scans the dataset directory and initializes caches."""
        if not os.path.exists(self.dataset_dir):
            print_warn(f"Dataset papkasi topilmadi, yaratilmoqda: {self.dataset_dir}")
            os.makedirs(self.dataset_dir, exist_ok=True)
            return

        for filename in os.listdir(self.dataset_dir):
            if filename.endswith('.json'):
                path = os.path.join(self.dataset_dir, filename)
                try:
                    with open(path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    # Handle empty files
                    if not content.strip():
                        # Initialize empty files as valid JSON array []
                        print_info(f"Bo'sh fayl aniqlandi: {filename}. Uni '[]' bilan to'ldirmoqdamiz...")
                        content = "[]"
                        with open(path, 'w', encoding='utf-8') as f:
                            f.write(content)

                    is_valid, err_msg = self.validate_content(content, filename)
                    if is_valid:
                        self.last_valid_content[path] = content
                    else:
                        print_warn(f"[OGOHLANTIRISH] {filename} yaroqsiz holatda. Iltimos uni tuzating!\n{err_msg}")
                        # Keep it in cache as is, but mark it. We won't revert it unless they edit it.
                        self.last_valid_content[path] = content
                except Exception as e:
                    print_err(f"{filename} faylini o'qishda xatolik: {e}")

    def check_file_once(self, path):
        """Checks a single file once and returns status."""
        filename = os.path.basename(path)
        if not os.path.exists(path):
            print_err(f"Fayl topilmadi: {path}")
            return False

        try:
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Auto-initialize empty file
            if not content.strip():
                print_info(f"Bo'sh fayl aniqlandi: {filename}. Uni '[]' bilan to'ldirmoqdamiz...")
                content = "[]"
                with open(path, 'w', encoding='utf-8') as f:
                    f.write(content)
                self.last_valid_content[path] = content

            is_valid, err = self.validate_content(content, filename)
            if is_valid:
                print_ok(f"[OK] {filename} to'g'ri shakllantirilgan.")
                return True
            else:
                print_err(f"[XATO] {filename} yaroqsiz:\n{err}")
                return False
        except Exception as e:
            print_err(f"[XATO] {filename} faylini o'qishda xatolik: {e}")
            return False

    def check_all(self):
        """Checks all JSON files in the dataset directory."""
        print_info("Barcha fayllarni tekshirish boshlanmoqda...")
        success = True
        for filename in os.listdir(self.dataset_dir):
            if filename.endswith('.json'):
                path = os.path.join(self.dataset_dir, filename)
                if not self.check_file_once(path):
                    success = False
        return success

    def handle_file_event(self, path, is_schema):
        """Handles a file change event."""
        filename = os.path.basename(path)
        
        if is_schema:
            if os.path.isdir(self.schema_path):
                print_info(f"\nSchema o'zgardi: {filename}. Kesh tozalanmoqda...")
                if filename in self.schema_cache:
                    del self.schema_cache[filename]
                schema = self.get_schema(filename)
                if schema:
                    print_ok(f"Yangi schema '{filename}' muvaffaqiyatli yuklandi.")
            else:
                print_info("\nSchema o'zgardi. Kesh tozalanmoqda...")
                self.schema_cache = {}
                schema = self.get_schema(filename)
                if schema:
                    print_ok("Yangi schema muvaffaqiyatli yuklandi.")
            return

        # It's a dataset json file
        try:
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
        except Exception as e:
            print_err(f"\nFaylni o'qishda xatolik ({filename}): {e}")
            return

        last_good = self.last_valid_content.get(path)
        
        # Prevent infinite revert loops if the contents are identical
        if last_good is not None and content == last_good:
            return

        is_valid, err_msg = self.validate_content(content, filename)
        
        if is_valid:
            print_ok(f"\n[TO'G'RI] {filename} muvaffaqiyatli saqlandi.")
            self.last_valid_content[path] = content
        else:
            print_err(f"\n[XATOLIK ANIQLANDI] {filename} faylida xato bor!")
            print(err_msg, file=sys.stderr)
            
            if last_good is not None:
                print_warn(f"Fayl oxirgi to'g'ri holatiga qaytarilmoqda (REVERT)...")
                try:
                    with open(path, 'w', encoding='utf-8') as f:
                        f.write(last_good)
                    print_ok(f"Fayl muvaffaqiyatli qaytarildi.")
                except Exception as e:
                    print_err(f"Faylni qaytarishda xatolik yuz berdi: {e}")
            else:
                # If there's no backup (e.g. newly created file that was invalid from start)
                print_warn("Ushbu fayl uchun oxirgi to'g'ri holat topilmadi. '[]' holatiga keltirmoqdamiz...")
                try:
                    with open(path, 'w', encoding='utf-8') as f:
                        f.write("[]")
                    self.last_valid_content[path] = "[]"
                    print_ok("Fayl '[]' holatiga muvaffaqiyatli o'tkazildi.")
                except Exception as e:
                    print_err(f"Faylni tozalashda xatolik: {e}")

class DatasetWatchHandler(FileSystemEventHandler):
    def __init__(self, validator_instance):
        self.val = validator_instance
        self.last_triggered = {}

    def process(self, path):
        path = os.path.abspath(path)
        is_json = path.endswith('.json') and os.path.dirname(path) == self.val.dataset_dir
        
        if os.path.isdir(self.val.schema_path):
            is_schema = path.endswith('.json') and os.path.dirname(path) == self.val.schema_path
        else:
            is_schema = path == self.val.schema_path
        
        if not (is_json or is_schema):
            return

        now = time.time()
        # Debounce multiple close/write events
        if path in self.last_triggered and (now - self.last_triggered[path]) < 0.3:
            return
        self.last_triggered[path] = now

        # Tiny sleep to let editor write completely
        time.sleep(0.05)
        self.val.handle_file_event(path, is_schema)

    def on_modified(self, event):
        if not event.is_directory:
            self.process(event.src_path)

    def on_created(self, event):
        if not event.is_directory:
            self.process(event.src_path)

def main():
    parser = argparse.ArgumentParser(description="Dataset JSON fayllarini va schemani tekshiruvchi va kuzatuvchi script.")
    parser.add_argument("--watch", action="store_true", help="Fayllarni real-vaqtda kuzatish va xatolik bo'lsa revert qilish")
    parser.add_argument("--schema", default="schema", help="JSON Schema fayli yoki papkasi manzili")
    parser.add_argument("--dir", default="dataset", help="JSON dataset fayllari joylashgan papka")
    parser.add_argument("--file", help="Faqat bitta faylni tekshirish")
    
    args = parser.parse_args()
    
    validator = DatasetValidator(dataset_dir=args.dir, schema_path=args.schema)
    
    if args.file:
        success = validator.check_file_once(args.file)
        sys.exit(0 if success else 1)
        
    if not args.watch:
        success = validator.check_all()
        sys.exit(0 if success else 1)
        
    # Start watch mode
    print_info("Kuzatuv (Watch) rejimi yoqildi...")
    validator.initialize_file_caches()
    
    event_handler = DatasetWatchHandler(validator)
    observer = Observer()
    
    # Watch dataset directory
    observer.schedule(event_handler, path=validator.dataset_dir, recursive=False)
    # Watch schema file directory to catch schema updates
    if os.path.isdir(validator.schema_path):
        schema_dir = validator.schema_path
    else:
        schema_dir = os.path.dirname(validator.schema_path) or "."
    observer.schedule(event_handler, path=schema_dir, recursive=False)
    
    observer.start()
    print_ok(f"Kuzatuv boshlandi. '{args.dir}' papkasidagi o'zgarishlar va '{args.schema}' nazorat qilinmoqda.")
    print_info("To'xtatish uchun Ctrl+C bosing.")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print_info("\nKuzatuv to'xtatilmoqda...")
        observer.stop()
    observer.join()

if __name__ == "__main__":
    main()
