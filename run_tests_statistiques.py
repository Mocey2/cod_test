#!/usr/bin/env python
"""
Exécution des tests statistiques — CoolDeal
Compte les modèles, vues, URLs, templates (aligné TESTS_STATISTIQUES.md).
Usage: python run_tests_statistiques.py
"""
import os
import re

ROOT = os.path.dirname(os.path.abspath(__file__))
APPS = ["website", "shop", "customer", "client", "contact", "base"]


def count_models():
    n = 0
    for app in APPS:
        path = os.path.join(ROOT, app, "models.py")
        if not os.path.isfile(path):
            continue
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                if re.match(r"^class\s+\w+.*\(models\.Model\)", line):
                    n += 1
    return n


def count_views():
    n = 0
    for app in APPS:
        path = os.path.join(ROOT, app, "views.py")
        if not os.path.isfile(path):
            continue
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                if re.match(r"^def\s+\w+\s*\(", line):
                    n += 1
    return n


def count_url_patterns():
    n = 0
    for app in APPS:
        path = os.path.join(ROOT, app, "urls.py")
        if not os.path.isfile(path):
            continue
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                if "path(" in line and not line.strip().startswith("#"):
                    n += 1
    # cooldeal/urls.py
    path = os.path.join(ROOT, "cooldeal", "urls.py")
    if os.path.isfile(path):
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                if "path(" in line and not line.strip().startswith("#"):
                    n += 1
    return n


def count_templates():
    n = 0
    for app in APPS:
        tpl_dir = os.path.join(ROOT, app, "templates")
        if not os.path.isdir(tpl_dir):
            continue
        for root, _dirs, files in os.walk(tpl_dir):
            for f in files:
                if f.endswith(".html"):
                    n += 1
    return n


def count_migrations():
    n = 0
    for app in APPS:
        mig_dir = os.path.join(ROOT, app, "migrations")
        if not os.path.isdir(mig_dir):
            continue
        for f in os.listdir(mig_dir):
            if f.endswith(".py") and f != "__init__.py":
                n += 1
    return n


def main():
    models = count_models()
    views = count_views()
    urls = count_url_patterns()
    templates = count_templates()
    migrations = count_migrations()
    print("=== TESTS STATISTIQUES — Résultats ===\n")
    print(f"Modèles (models.Model):     {models}")
    print(f"Vues (def dans views.py):   {views}")
    print(f"Routes (path dans urls):    {urls}")
    print(f"Templates HTML:             {templates}")
    print(f"Migrations (.py hors __):   {migrations}")
    print("\n--- Synthèse ---")
    print(f"Total indicateurs: 5 (modèles, vues, URLs, templates, migrations)")
    print(f"Statut: OK — Comptages exécutés.")
    return 0


if __name__ == "__main__":
    exit(main())
