import os

files = [
    'audit_access_list.html', 'audit_permissions_list.html',
    'datasourcetype_form.html', 'datasourcetype_list.html',
    'glossary_detail.html', 'glossary_form.html', 'glossary_list.html',
    'glossaryterm_form.html', 'governancerole_form.html', 'governancerole_list.html',
    'licence_form.html', 'licence_list.html', 'tag_form.html', 'tag_list.html',
    'visibilitylevel_form.html', 'visibilitylevel_list.html'
]

dir_path = 'portal/templates/panel/'

for f in files:
    path = os.path.join(dir_path, f)
    with open(path, 'r', encoding='utf-8') as file:
        content = file.read()
    
    # Replace extends
    content = content.replace('{% extends "portal/base.html" %}', '{% extends "portal/panel/base.html" %}')
    
    # Remove wrappers
    lines = content.split('\n')
    new_lines = []
    for line in lines:
        if 'class="container mt-4 mb-5"' in line or 'class="page-shell"' in line:
            continue
        new_lines.append(line)
        
    # Remove the last two </div> before {% endblock %}
    content = '\n'.join(new_lines)
    content = content.replace('    </div>\n</div>\n{% endblock %}', '{% endblock %}')
    content = content.replace('    </div>\n</div>\n\n{% endblock %}', '{% endblock %}')
    content = content.replace('    </div>\n</div>\n\n\n{% endblock %}', '{% endblock %}')
    
    with open(path, 'w', encoding='utf-8') as file:
        file.write(content)

print('Templates updated!')
