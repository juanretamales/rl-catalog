from django.shortcuts import render, get_object_or_404
from core.models import Artifact, ArtifactAttachment
from core.utils.content_utils import render_markdown_safe
from core.utils import get_latest_active_attachments

def artifact_detail_view(request, pk):
    artifact = get_object_or_404(Artifact.objects.select_related("owner", "created_by", "updated_by"), pk=pk)
    
    # Inputs and Outputs
    inputs = artifact.inputs.select_related("data_source_type").all()
    outputs = artifact.outputs.select_related("data_source_type").all()
    
    # Render markdown if description exists
    content_html = ""
    if artifact.description:
        content_html = render_markdown_safe(artifact.description)

    attachments = get_latest_active_attachments(
        ArtifactAttachment,
        'artifact',
        artifact
    )

    context = {
        "artifact": artifact,
        "inputs": inputs,
        "outputs": outputs,
        "content_html": content_html,
        "attachments": attachments,
    }
    return render(request, "portal/site/catalog/artifact_detail.html", context)
