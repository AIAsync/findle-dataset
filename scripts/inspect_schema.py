#!/usr/bin/env python3
import os
import sys
import json
import argparse

# Terminal colors for rich aesthetics
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
MAGENTA = "\033[95m"
CYAN = "\033[96m"
WHITE = "\033[97m"
RESET = "\033[0m"
BOLD = "\033[1m"
UNDERLINE = "\033[4m"

def print_err(msg):
    print(f"{RED}{msg}{RESET}", file=sys.stderr)

def print_ok(msg):
    print(f"{GREEN}{msg}{RESET}")

def print_warn(msg):
    print(f"{YELLOW}{msg}{RESET}")

def print_info(msg):
    print(f"{CYAN}{msg}{RESET}")

def print_bold(msg):
    print(f"{BOLD}{msg}{RESET}")

def print_header(msg):
    print(f"{BOLD}{MAGENTA}{'='*60}{RESET}")
    print(f"{BOLD}{BLUE} {msg}{RESET}")
    print(f"{BOLD}{MAGENTA}{'='*60}{RESET}")

def resolve_schema_path(path_arg):
    """Resolves various forms of schema file paths to the actual path."""
    if os.path.exists(path_arg):
        return os.path.abspath(path_arg)
        
    # Try adding .json
    if os.path.exists(path_arg + ".json"):
        return os.path.abspath(path_arg + ".json")
        
    # Try looking in 'schema' folder
    schema_folder_path = os.path.join("schema", path_arg)
    if os.path.exists(schema_folder_path):
        return os.path.abspath(schema_folder_path)
        
    if os.path.exists(schema_folder_path + ".json"):
        return os.path.abspath(schema_folder_path + ".json")
        
    return None

def get_categories(schema_data):
    """Extracts all category names from the schema."""
    items_def = schema_data.get("items", {})
    
    # Try to read from enum first
    enum_list = items_def.get("properties", {}).get("name", {}).get("enum", [])
    if enum_list:
        return [str(c) for c in enum_list]
        
    # Fallback to allOf parsing
    categories = []
    all_of = items_def.get("allOf", [])
    for cond in all_of:
        if_part = cond.get("if")
        if not if_part:
            continue
        name_props = if_part.get("properties", {}).get("name", {})
        cat_name = name_props.get("const")
        if not cat_name:
            cat_enum = name_props.get("enum", [])
            if cat_enum:
                cat_name = cat_enum[0]
        if cat_name:
            categories.append(str(cat_name))
            
    return sorted(categories)

def find_category_schema(schema_data, target_category):
    """Searches for a category in the schema (supports exact and partial matches)."""
    items_def = schema_data.get("items", {})
    all_of = items_def.get("allOf", [])
    
    target_category_lower = target_category.strip().lower()
    
    exact_match = None
    partial_matches = []
    
    for cond in all_of:
        if_part = cond.get("if")
        then_part = cond.get("then")
        if not if_part or not then_part:
            continue
            
        name_props = if_part.get("properties", {}).get("name", {})
        cat_name = name_props.get("const")
        if not cat_name:
            cat_enum = name_props.get("enum", [])
            if cat_enum:
                cat_name = cat_enum[0]
                
        if not cat_name:
            continue
            
        cat_name_str = str(cat_name)
        cat_name_lower = cat_name_str.strip().lower()
        
        if cat_name_lower == target_category_lower:
            exact_match = (cat_name_str, then_part)
            break
            
        if target_category_lower in cat_name_lower:
            partial_matches.append((cat_name_str, then_part))
            
    if exact_match:
        return exact_match[0], exact_match[1], []
        
    if len(partial_matches) == 1:
        return partial_matches[0][0], partial_matches[0][1], []
        
    if len(partial_matches) > 1:
        return None, None, [m[0] for m in partial_matches]
        
    return None, None, []

def format_schema(schema, required_fields=None, indent=""):
    """Recursively formats a JSON schema into a readable tree string list."""
    if required_fields is None:
        required_fields = []
    
    lines = []
    schema_type = schema.get("type")
    
    if schema_type == "object" or "properties" in schema:
        properties = schema.get("properties", {})
        required = schema.get("required", [])
        
        props = list(properties.keys())
        for i, prop_name in enumerate(props):
            prop_schema = properties[prop_name]
            is_last = (i == len(props) - 1)
            marker = "└── " if is_last else "├── "
            child_indent = "    " if is_last else "│   "
            
            prop_type = prop_schema.get("type")
            type_str = ""
            
            # Detect nested structures
            is_nested_object = (prop_type == "object" or "properties" in prop_schema)
            is_nested_array_of_objects = False
            items_schema = None
            
            if prop_type == "array" and "items" in prop_schema:
                items_schema = prop_schema["items"]
                if isinstance(items_schema, dict):
                    items_type = items_schema.get("type")
                    if items_type == "object" or "properties" in items_schema:
                        is_nested_array_of_objects = True
                        type_str = "array of objects"
                    else:
                        type_str = f"array of {items_type or 'unknown'}"
                else:
                    type_str = "array"
            elif isinstance(prop_type, list):
                type_str = " | ".join(prop_type)
            elif prop_type:
                type_str = str(prop_type)
            else:
                type_str = "unknown"
                
            desc = prop_schema.get("description", "")
            desc_str = f" - {desc}" if desc else ""
            
            # Formatting elements with terminal colors
            req_str = f" {BOLD}{RED}[Majburiy]{RESET}" if prop_name in required else ""
            formatted_type = f"{CYAN}({type_str}){RESET}"
            formatted_name = f"{BOLD}{YELLOW}{prop_name}{RESET}" if prop_name in required else f"{YELLOW}{prop_name}{RESET}"
            
            # Enum values
            enum_values = prop_schema.get("enum")
            enum_str = ""
            if enum_values:
                if len(enum_values) <= 5:
                    enum_str = f" {GREEN}[Qiymatlar: {', '.join(map(str, enum_values))}]{RESET}"
                else:
                    enum_str = f" {GREEN}[Qiymatlar: {', '.join(map(str, enum_values[:5]))}, ... ({len(enum_values)} ta)]{RESET}"
            
            lines.append(f"{indent}{marker}{formatted_name} {formatted_type}{desc_str}{req_str}{enum_str}")
            
            if is_nested_object:
                lines.extend(format_schema(prop_schema, prop_schema.get("required", []), indent + child_indent))
            elif is_nested_array_of_objects and items_schema:
                lines.extend(format_schema(items_schema, items_schema.get("required", []), indent + child_indent))
                
    return lines

def main():
    parser = argparse.ArgumentParser(
        description="JSON Schemadagi mahsulot strukturasini qisqa va tushunarli ko'rinishda chiqaruvchi script.",
        formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument("schema", nargs="?", default="elektronika", 
                        help="Sxema fayli nomi yoki yo'li (masalan, elektronika, elektronika.json, schema/elektronika.json)")
    parser.add_argument("category", nargs="?", default=None, 
                        help="Mahsulot toifasi nomi (masalan, Smartphones, Laptops)")
    
    args = parser.parse_args()
    
    schema_path = resolve_schema_path(args.schema)
    if not schema_path:
        print_err(f"Xatolik: Sxema fayli topilmadi: {args.schema}")
        # List files in schema directory
        if os.path.exists("schema"):
            files = [f for f in os.listdir("schema") if f.endswith(".json")]
            if files:
                print_info("\nMavjud sxema fayllari:")
                for f in sorted(files):
                    name = f.replace(".json", "")
                    print(f" - {name} (schema/{f})")
        sys.exit(1)
        
    try:
        with open(schema_path, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if not content:
                print_err(f"Xatolik: {schema_path} fayli bo'sh!")
                sys.exit(1)
            schema_data = json.loads(content)
    except json.JSONDecodeError as e:
        print_err(f"Xatolik: {schema_path} fayli noto'g'ri JSON formatida: {e}")
        sys.exit(1)
    except Exception as e:
        print_err(f"Xatolik: Faylni o'qishda xatolik yuz berdi: {e}")
        sys.exit(1)
        
    categories = get_categories(schema_data)
    
    if not args.category:
        print_header(f"Sxema: {os.path.basename(schema_path)}")
        if not categories:
            print_warn("Ushbu sxemada toifalar (categories) topilmadi yoki sxema formati mos kelmaydi.")
            sys.exit(0)
            
        print_bold(f"\nJami toifalar soni: {len(categories)}")
        print_info("\nMavjud toifalar (categories):")
        for cat in categories:
            print(f" - {cat}")
            
        print("\n" + f"{BOLD}Maslahat:{RESET} Ma'lum bir toifaning strukturasini ko'rish uchun:")
        script_name = os.path.basename(sys.argv[0])
        schema_name = os.path.basename(schema_path).replace(".json", "")
        example_cat = categories[0] if categories else "Smartphones"
        print(f"  python scripts/{script_name} {schema_name} \"{example_cat}\"")
        sys.exit(0)
        
    # Search for specific category
    cat_name, then_part, partials = find_category_schema(schema_data, args.category)
    
    if not cat_name:
        print_err(f"Xatolik: '{args.category}' toifasi topilmadi.")
        if partials:
            print_info("\nShunga o'xshash toifalar:")
            for p in partials:
                print(f" - {p}")
        else:
            print_info("\nMavjud barcha toifalar:")
            for c in categories:
                print(f" - {c}")
        sys.exit(1)
        
    # Extract item schema
    items_schema = then_part.get("properties", {}).get("items", {}).get("items")
    if not items_schema or not isinstance(items_schema, dict):
        print_err(f"Xatolik: '{cat_name}' toifasi uchun mahsulot strukturasi topilmadi (schema formatini tekshiring).")
        sys.exit(1)
        
    # Merge parent item schema if it exists (e.g., brand, model, release, color)
    parent_item_schema = schema_data.get("items", {}).get("properties", {}).get("items", {}).get("items")
    if isinstance(parent_item_schema, dict):
        import copy
        merged_schema = copy.deepcopy(parent_item_schema)
        # Merge properties
        if "properties" in items_schema:
            merged_schema.setdefault("properties", {}).update(items_schema["properties"])
        # Merge required
        if "required" in items_schema:
            parent_reqs = merged_schema.setdefault("required", [])
            for r in items_schema["required"]:
                if r not in parent_reqs:
                    parent_reqs.append(r)
        items_schema = merged_schema

    print_header(f"TOIFA: {cat_name}")
    print(f"{BOLD}Sxema fayli:{RESET} {schema_path}")
    
    required_fields = items_schema.get("required", [])
    if required_fields:
        req_list_str = ", ".join([f"{BOLD}{YELLOW}{f}{RESET}" for f in required_fields])
        print(f"{BOLD}Asosiy majburiy maydonlar:{RESET} {req_list_str}")
    else:
        print(f"{BOLD}Asosiy majburiy maydonlar:{RESET} (yo'q)")
        
    print(f"\n{BOLD}{UNDERLINE}Struktura:{RESET}")
    
    lines = format_schema(items_schema, required_fields)
    for line in lines:
        print(line)
        
    print()

if __name__ == "__main__":
    main()
