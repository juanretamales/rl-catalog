import os

tpl_dir = 'panel/templates/panel/catalog'
src_files = [
    'artifact_attachments.html',
    'artifact_attachment_form.html',
    'artifact_attachment_versions.html'
]

for src in src_files:
    dest_path = os.path.join(tpl_dir, src)
    
    with open(dest_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # fix the link
    content = content.replace('<a href="{% url \'panel_artifacts\' artifact.id %}">{{ artifact.name }}</a>', '{{ artifact.name }}')
    content = content.replace('<a href="{% url \'panel_artifacts\' artifact.id %}" class="btn btn-outline-secondary btn-sm mb-4">', '<a href="{% url \'panel_artifacts\' %}" class="btn btn-outline-secondary btn-sm mb-4">')

    with open(dest_path, 'w', encoding='utf-8') as f:
        f.write(content)
