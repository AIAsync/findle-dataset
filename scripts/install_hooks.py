#!/usr/bin/env python3
"""
Git Hooklarni O'rnatish Scripti
================================
Bu script pre-push hookni .git/hooks/ papkasiga o'rnatadi.
Hook dataset fayllarini schemaga tekshiradi va xato bo'lsa pushni to'xtatadi.

Foydalanish:
  python scripts/install_hooks.py
"""

import os
import sys
import shutil
import stat

# Terminal colors
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
MAGENTA = "\033[95m"
BOLD = "\033[1m"
DIM = "\033[2m"
RESET = "\033[0m"


def get_repo_root():
    """Skriptning joylashuviga asoslangan repo root topish."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.dirname(script_dir)


def main():
    repo_root = get_repo_root()
    hooks_dir = os.path.join(repo_root, ".git", "hooks")
    hooks_src_dir = os.path.join(repo_root, "scripts", "hooks")

    print(f"\n{BOLD}{MAGENTA}╔══════════════════════════════════════════════════╗{RESET}")
    print(f"{BOLD}{MAGENTA}║{RESET}  {BOLD}{CYAN}🔧 Findle Dataset — Git Hook O'rnatish{RESET}        {BOLD}{MAGENTA}║{RESET}")
    print(f"{BOLD}{MAGENTA}╚══════════════════════════════════════════════════╝{RESET}\n")

    # .git papkasini tekshirish
    if not os.path.isdir(os.path.join(repo_root, ".git")):
        print(f"  {RED}❌ Xatolik: Bu loyiha git repository emas!{RESET}")
        print(f"  {DIM}   Avval 'git init' buyrug'ini bajaring.{RESET}")
        sys.exit(1)

    # hooks papkasini yaratish
    os.makedirs(hooks_dir, exist_ok=True)

    # Hook fayli manbasi — scripts/hooks/ papkasidan yoki to'g'ridan-to'g'ri yozamiz
    hook_source = os.path.join(hooks_src_dir, "pre-push")
    hook_dest = os.path.join(hooks_dir, "pre-push")

    if os.path.exists(hook_source):
        # Agar scripts/hooks/ papkasida hook fayli mavjud bo'lsa, nusxa olish
        if os.path.exists(hook_dest):
            # Eski hookni zaxiralash
            backup = hook_dest + ".backup"
            shutil.copy2(hook_dest, backup)
            print(f"  {YELLOW}⚠ Eski pre-push hook zaxiralandi: {os.path.basename(backup)}{RESET}")

        shutil.copy2(hook_source, hook_dest)
        print(f"  {GREEN}✅ pre-push hook nusxalandi{RESET}")
    else:
        # Hook allaqachon .git/hooks/ da mavjudligini tekshirish
        if os.path.exists(hook_dest):
            print(f"  {GREEN}✅ pre-push hook allaqachon mavjud{RESET}")
        else:
            print(f"  {RED}❌ Hook manba fayli topilmadi: {hook_source}{RESET}")
            print(f"  {DIM}   Avval scripts/hooks/pre-push faylini yarating.{RESET}")
            sys.exit(1)

    # Executable qilish
    st = os.stat(hook_dest)
    os.chmod(hook_dest, st.st_mode | stat.S_IEXEC | stat.S_IXGRP | stat.S_IXOTH)
    print(f"  {GREEN}✅ pre-push hook executable qilindi{RESET}")

    # Natija
    print(f"\n  {BOLD}{GREEN}Hook muvaffaqiyatli o'rnatildi!{RESET}")
    print(f"  {DIM}Endi 'git push' qilganingizda dataset fayllari avtomatik tekshiriladi.{RESET}")
    print(f"  {DIM}Tekshiruvni chetlab o'tish: git push --no-verify{RESET}\n")


if __name__ == "__main__":
    main()
