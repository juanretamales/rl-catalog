import os

# Mapping of template filename to its new path within portal/panel/
mapping = {
    "home.html": "dashboard/home.html",
    
    "datasource_form.html": "catalog/datasource_form.html",
    "datasource_governance.html": "catalog/datasource_governance.html",
    "datasource_permissions.html": "catalog/datasource_permissions.html",
    "datasource_relations.html": "catalog/datasource_relations.html",
    "datasourcetype_list.html": "catalog/datasourcetype_list.html",
    "datasourcetype_form.html": "catalog/datasourcetype_form.html",
    
    "glossary_list.html": "knowledge/glossary_list.html",
    "glossary_detail.html": "knowledge/glossary_detail.html",
    "glossary_form.html": "knowledge/glossary_form.html",
    "glossaryterm_form.html": "knowledge/glossaryterm_form.html",
    "datadomains.html": "knowledge/datadomains.html",
    "datadomain_form.html": "knowledge/datadomain_form.html",
    "datadomain_confirm_delete.html": "knowledge/datadomain_confirm_delete.html",
    
    "organizations.html": "organization/organizations.html",
    "organization_form.html": "organization/organization_form.html",
    "organization_confirm_delete.html": "organization/organization_confirm_delete.html",
    "users.html": "organization/users.html",
    "user_form.html": "organization/user_form.html",
    "user_confirm_delete.html": "organization/user_confirm_delete.html",
    "governancerole_list.html": "organization/governancerole_list.html",
    "governancerole_form.html": "organization/governancerole_form.html",
    "contributionrole_list.html": "organization/contributionrole_list.html",
    "contributionrole_form.html": "organization/contributionrole_form.html",
    "artifactrole_list.html": "organization/artifactrole_list.html",
    "artifactrole_form.html": "organization/artifactrole_form.html",
    
    "audit_access_list.html": "access/audit_access_list.html",
    "audit_permissions_list.html": "access/audit_permissions_list.html",
    "visibilitylevel_list.html": "access/visibilitylevel_list.html",
    "visibilitylevel_form.html": "access/visibilitylevel_form.html",
    
    "classification_list.html": "metadata/classification_list.html",
    "classification_form.html": "metadata/classification_form.html",
    "classificationoption_list.html": "metadata/classificationoption_list.html",
    "classificationoption_form.html": "metadata/classificationoption_form.html",
    "licence_list.html": "metadata/licence_list.html",
    "licence_form.html": "metadata/licence_form.html",
    "tag_list.html": "metadata/tag_list.html",
    "tag_form.html": "metadata/tag_form.html",
}

def update_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    updated = False
    for filename, new_path in mapping.items():
        old_str = f"portal/panel/{filename}"
        new_str = f"portal/panel/{new_path}"
        if old_str in content:
            content = content.replace(old_str, new_str)
            updated = True
            
    if updated:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Updated: {filepath}")

# Process views directory
for root, _, files in os.walk('portal/views'):
    for file in files:
        if file.endswith('.py'):
            update_file(os.path.join(root, file))

# Process urls_panel.py
update_file('portal/urls_panel.py')

print("Done updating python references.")
