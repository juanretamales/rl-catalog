import os
import re

mapping = {
    r'fas fa-search': 'bi bi-search',
    r'fas fa-times': 'bi bi-x-lg',
    r'fas fa-plus': 'bi bi-plus-lg',
    r'fas fa-edit': 'bi bi-pencil-square',
    r'fas fa-trash': 'bi bi-trash',
    r'fas fa-cogs': 'bi bi-gear',
    r'fas fa-tachometer-alt': 'bi bi-speedometer2',
    r'fas fa-box-open': 'bi bi-box-seam',
    r'fas fa-chevron-down': 'bi bi-chevron-down',
    r'fas fa-database': 'bi bi-database',
    r'fas fa-project-diagram': 'bi bi-diagram-3',
    r'fas fa-book-open': 'bi bi-journal-bookmark',
    r'fas fa-book': 'bi bi-book',
    r'fas fa-globe': 'bi bi-globe2',
    r'fas fa-tags': 'bi bi-tags',
    r'fas fa-sitemap': 'bi bi-people',
    r'fas fa-building': 'bi bi-building',
    r'fas fa-users': 'bi bi-people-fill',
    r'fas fa-balance-scale': 'bi bi-bank',
    r'fas fa-user-shield': 'bi bi-shield-check',
    r'fas fa-user-edit': 'bi bi-person-gear',
    r'fas fa-user-cog': 'bi bi-person-gear',
    r'fas fa-layer-group': 'bi bi-layers',
    r'fas fa-list': 'bi bi-list-ul',
    r'fas fa-id-card': 'bi bi-person-vcard',
    r'fas fa-shield-alt': 'bi bi-shield-lock',
    r'fas fa-eye': 'bi bi-eye',
    r'fas fa-history': 'bi bi-clock-history',
    r'fas fa-clipboard-list': 'bi bi-clipboard2-check',
    r'fas fa-external-link-alt': 'bi bi-box-arrow-up-right',
    r'fas fa-check': 'bi bi-check-lg',
    r'fas fa-undo': 'bi bi-arrow-counterclockwise',
    r'fas fa-download': 'bi bi-download',
    r'fas fa-upload': 'bi bi-upload',
    r'fas fa-info-circle': 'bi bi-info-circle',
    r'fas fa-exclamation-triangle': 'bi bi-exclamation-triangle',
    r'fas fa-key': 'bi bi-key',
    r'fas fa-lock': 'bi bi-lock',
    r'fas fa-unlock': 'bi bi-unlock',
    r'fas fa-cog': 'bi bi-gear',
    r'far fa-': 'bi bi-', # Fallback
}

def replace_icons(directory):
    files_modified = 0
    for root, dirs, files in os.walk(directory):
        for file in files:
            if file.endswith(".html"):
                path = os.path.join(root, file)
                with open(path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                new_content = content
                for fa, bi in mapping.items():
                    new_content = re.sub(r'\b' + fa + r'\b', bi, new_content)
                
                # specific check for fa-fw (we can just leave it as it doesn't hurt, or replace it)
                # Bootstrap icons don't need fa-fw but it might be harmless.
                # Let's remove fa-fw if it's there with a bi icon.
                new_content = re.sub(r'(bi bi-[\w-]+)\s+fa-fw', r'\1', new_content)
                
                if new_content != content:
                    with open(path, 'w', encoding='utf-8') as f:
                        f.write(new_content)
                    files_modified += 1
                    print(f"Modified: {path}")

    print(f"Total files modified: {files_modified}")

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    replace_icons(os.path.join(base_dir, "portal", "templates", "portal", "panel"))
