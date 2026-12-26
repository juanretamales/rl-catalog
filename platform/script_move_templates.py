import os
import shutil

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
base_dir = os.path.join(SCRIPT_DIR, "portal", "templates", "portal")

moves = {
    "inicio.html": "site/home/inicio.html",
    "datasources.html": "site/catalog/datasources.html",
    "datasource_detail.html": "site/catalog/datasource_detail.html",
    "artifact_list.html": "site/catalog/artifact_list.html",
    "artifact_detail.html": "site/catalog/artifact_detail.html",
    "concepts.html": "site/knowledge/concepts.html",
    "datadomains.html": "site/knowledge/datadomains.html",
    "datadomain.html": "site/knowledge/datadomain.html",
    "glossary_detail.html": "site/knowledge/glossary_detail.html",
    "organizations.html": "site/organization/organizations.html",
    "organization.html": "site/organization/organization.html",
    "responsables.html": "site/organization/responsables.html",
    "datasource_form.html": "panel/datasource_form.html",
    "datasource_governance.html": "panel/datasource_governance.html",
    "datasource_permissions.html": "panel/datasource_permissions.html",
    "datasource_relations.html": "panel/datasource_relations.html",
}

for src, dst in moves.items():
    src_path = os.path.join(base_dir, src)
    dst_path = os.path.join(base_dir, dst)
    
    if os.path.exists(src_path):
        os.makedirs(os.path.dirname(dst_path), exist_ok=True)
        shutil.move(src_path, dst_path)
        print(f"Moved {src} to {dst}")
    else:
        print(f"File {src} not found in root")

print("Templates moved.")

# Now update the python views
views_dir = os.path.join(SCRIPT_DIR, "portal", "views")
replacements = {
    '"portal/' + src + '"': '"portal/' + dst + '"' for src, dst in moves.items()
}
replacements.update({
    "'portal/" + src + "'": "'portal/" + dst + "'" for src, dst in moves.items()
})

updated_files = 0
for root, _, files in os.walk(views_dir):
    for f in files:
        if f.endswith(".py"):
            path = os.path.join(root, f)
            with open(path, "r", encoding="utf-8") as file:
                content = file.read()
            
            new_content = content
            for old_str, new_str in replacements.items():
                new_content = new_content.replace(old_str, new_str)
            
            if new_content != content:
                with open(path, "w", encoding="utf-8") as file:
                    file.write(new_content)
                print(f"Updated {path}")
                updated_files += 1

print(f"Updated {updated_files} views.")
