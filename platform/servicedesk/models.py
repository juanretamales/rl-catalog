from django.db import models
from core.models import DataSource
from django.conf import settings

# Create your models here.
class Attachment(models.Model):
    url = models.URLField()
    checksum = models.CharField(max_length=255)
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='uploaded_attachments'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='created_attachments'
    )



class AccessRequest(models.Model):
    """Internal ticket to request *external* access to an underlying DataSource (DB/API/filesystem/etc).

    IMPORTANT: This does NOT grant permissions inside the catalog itself. Catalog permissions are handled
    separately (e.g., Django object permissions / groups). This model is only an approval workflow.
    """

    class Status(models.TextChoices):
        REQUESTED = "requested", "Requested"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        CANCELLED = "cancelled", "Cancelled"
        FULFILLED = "fulfilled", "Fulfilled"  # when external access is confirmed active

    class Level(models.TextChoices):
        READER = "reader", "Reader"
        EDITOR = "editor", "Editor"
        ADMIN = "admin", "Administrator"

    datasource = models.ForeignKey(DataSource, on_delete=models.CASCADE, related_name="access_requests")

    # who creates the ticket (must have login_habilitado=True at application/service level)
    requester = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name="created_access_requests"
    )

    # who the access is for (can be a non-login user record)
    target_user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name="access_requests_as_target"
    )

    requested_level = models.CharField(max_length=20, choices=Level.choices)
    justification = models.TextField(blank=True, null=True)

    status = models.CharField(max_length=20, choices=Status.choices, default=Status.REQUESTED)

    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="reviewed_access_requests"
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    review_comment = models.TextField(blank=True, null=True)

    evidence_attachment = models.ForeignKey(
        "Attachment", on_delete=models.SET_NULL, blank=True, null=True,
        related_name="used_as_evidence_in_access_requests"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    provisioned_account = models.CharField(
        max_length=255, blank=True, null=True, 
        help_text="Cuenta externa o email asignado en el sistema real al momento de aprobar."
    )


class AccessRequestComment(models.Model):
    request = models.ForeignKey(AccessRequest, on_delete=models.CASCADE, related_name="comments")
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name="access_request_comments_as_author"
    )
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)



# class DataSourceAccess(models.Model):
#     """Audit record of *external* access to the underlying DataSource.

#     This is a declared/audited record (with evidence and lifecycle), NOT an enforcement mechanism for
#     catalog permissions.
#     """

#     class Status(models.TextChoices):
#         PENDING = "pending", "Pending"   # approved, waiting to be provisioned externally
#         ACTIVE = "active", "Active"
#         REVOKED = "revoked", "Revoked"
#         EXPIRED = "expired", "Expired"

#     class Level(models.TextChoices):
#         READER = "reader", "Reader"
#         EDITOR = "editor", "Editor"
#         ADMIN = "admin", "Administrator"

#     datasource = models.ForeignKey(DataSource, on_delete=models.CASCADE, related_name="external_accesses")
#     user = models.ForeignKey(
#         settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
#         related_name="external_datasource_accesses"
#     )

#     access_level = models.CharField(max_length=20, choices=Level.choices)
#     status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)

#     evidence_attachment = models.ForeignKey(
#         "Attachment", on_delete=models.SET_NULL, blank=True, null=True,
#         related_name="used_as_evidence_in_external_accesses"
#     )
#     notes = models.TextField(blank=True, null=True)

#     granted_by = models.ForeignKey(
#         settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
#         related_name="granted_external_accesses"
#     )
#     granted_at = models.DateTimeField(auto_now_add=True)
#     activated_at = models.DateTimeField(null=True, blank=True)
#     revoked_at = models.DateTimeField(null=True, blank=True)

#     source_request = models.ForeignKey(
#         AccessRequest, on_delete=models.SET_NULL, null=True, blank=True,
#         related_name="resulting_accesses"
#     )

#     class Meta:
#         constraints = [
#             models.UniqueConstraint(fields=["datasource", "user"], name="uniq_external_access_per_user_ds")
#         ]

# class DataSourceAccessRelation(models.Model):
#     from_access = models.ForeignKey(
#         DataSourceAccess, on_delete=models.CASCADE,
#         related_name='access_relations_from'
#     )
#     to_access = models.ForeignKey(
#         DataSourceAccess, on_delete=models.CASCADE,
#         related_name='access_relations_to'
#     )
#     label = models.CharField(max_length=255, blank=True, null=True)
#     created_by = models.ForeignKey(
#         settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
#         related_name='created_access_relations'
#     )
#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_by = models.ForeignKey(
#         settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True,
#         related_name='updated_access_relations'
#     )
#     updated_at = models.DateTimeField(auto_now=True)

