from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

class UserOrganizationMembership(models.Model):
    """
    ES:
    Representa la pertenencia formal de un usuario a una organización.
    """
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        INACTIVE = "INACTIVE", "Inactive"
        DELETED = "DELETED", "Deleted"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="organization_memberships",
        help_text="Usuario asociado"
    )
    
    organization = models.ForeignKey(
        "core.Organization",
        on_delete=models.PROTECT,
        related_name="memberships",
        help_text="Organización a la que pertenece el usuario"
    )
    
    organization_role = models.ForeignKey(
        "core.OrganizationRole",
        on_delete=models.PROTECT,
        related_name="memberships",
        help_text="Rol organizacional del usuario en esta pertenencia"
    )

    is_primary = models.BooleanField(
        default=False,
        help_text="Indica si esta es la membresía principal del usuario"
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
        help_text="Estado actual de la membresía"
    )

    valid_from = models.DateField(
        null=True, blank=True,
        help_text="Fecha de inicio de la membresía"
    )
    
    valid_until = models.DateField(
        null=True, blank=True,
        help_text="Fecha de término de la membresía"
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_memberships",
        help_text="Usuario que registró la membresía"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-is_primary", "-created_at"]
        indexes = [
            models.Index(fields=["user"]),
            models.Index(fields=["organization"]),
            models.Index(fields=["status"]),
            models.Index(fields=["is_primary"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["user"],
                condition=models.Q(is_primary=True, status="ACTIVE"),
                name="unique_active_primary_membership_per_user"
            )
        ]

    def is_valid_today(self):
        """
        Retorna True si status es ACTIVE y la fecha de hoy está dentro del rango de vigencia.
        """
        if self.status != self.Status.ACTIVE:
            return False
            
        today = timezone.now().date()
        if self.valid_from and self.valid_from > today:
            return False
        if self.valid_until and self.valid_until < today:
            return False
            
        return True

    def clean(self):
        """Validaciones de integridad."""
        if self.valid_from and self.valid_until and self.valid_from > self.valid_until:
            raise ValidationError("valid_from no puede ser mayor a valid_until.")
            
        if self.is_primary and self.status == self.Status.ACTIVE:
            qs = UserOrganizationMembership.objects.filter(
                user=self.user,
                is_primary=True,
                status=self.Status.ACTIVE
            )
            if self.pk:
                qs = qs.exclude(pk=self.pk)
            if qs.exists():
                raise ValidationError("El usuario ya tiene una membresía principal activa.")
        
        super().clean()

    def save(self, *args, **kwargs):
        """
        Intercepta save() para generar historial en UserOrganizationMembershipEvent.
        """
        is_new = self.pk is None
        old_instance = None
        
        if not is_new:
            try:
                old_instance = UserOrganizationMembership.objects.get(pk=self.pk)
            except UserOrganizationMembership.DoesNotExist:
                pass
                
        self.full_clean()
        super().save(*args, **kwargs)
        
        # User in kwargs if passed contextually for audit?
        # The prompt says "Para eventos automáticos desde save(), si no hay usuario explícito en contexto, permitir performed_by = None"
        # We assume performed_by=None since save() signature doesn't natively take user.
        # Alternatively, we could extract `user` from thread locals or kwargs, but None is explicitly approved.
        performed_by = kwargs.get('user', None) # If someone passes user=... to save() manually, wait, django save doesn't support extra kwargs by default without popping them.
        
        # We will not pop, just set performed_by=None.
        from .userOrganizationMembershipEvent import UserOrganizationMembershipEvent
        
        if is_new:
            UserOrganizationMembershipEvent.objects.create(
                membership=self,
                action="CREATED",
                performed_by=self.created_by,
                metadata={"status": self.status, "role": self.organization_role.code}
            )
            if self.is_primary:
                UserOrganizationMembershipEvent.objects.create(
                    membership=self, action="PRIMARY_ASSIGNED", performed_by=self.created_by
                )
            if self.status == self.Status.ACTIVE:
                UserOrganizationMembershipEvent.objects.create(
                    membership=self, action="ACTIVATED", performed_by=self.created_by
                )
            elif self.status == self.Status.INACTIVE:
                UserOrganizationMembershipEvent.objects.create(
                    membership=self, action="INACTIVATED", performed_by=self.created_by
                )
            elif self.status == self.Status.DELETED:
                UserOrganizationMembershipEvent.objects.create(
                    membership=self, action="DELETED", performed_by=self.created_by
                )
        else:
            if old_instance:
                if old_instance.status != self.status:
                    if self.status == self.Status.ACTIVE:
                        UserOrganizationMembershipEvent.objects.create(membership=self, action="ACTIVATED", performed_by=None)
                    elif self.status == self.Status.INACTIVE:
                        UserOrganizationMembershipEvent.objects.create(membership=self, action="INACTIVATED", performed_by=None)
                    elif self.status == self.Status.DELETED:
                        UserOrganizationMembershipEvent.objects.create(membership=self, action="DELETED", performed_by=None)
                        
                if old_instance.is_primary != self.is_primary:
                    if self.is_primary:
                        UserOrganizationMembershipEvent.objects.create(membership=self, action="PRIMARY_ASSIGNED", performed_by=None)
                    else:
                        UserOrganizationMembershipEvent.objects.create(membership=self, action="PRIMARY_REMOVED", performed_by=None)
                        
                if old_instance.organization_role_id != self.organization_role_id:
                    UserOrganizationMembershipEvent.objects.create(
                        membership=self, 
                        action="ROLE_CHANGED", 
                        performed_by=None,
                        metadata={"old_role": old_instance.organization_role.code, "new_role": self.organization_role.code}
                    )
                    
                if old_instance.valid_from != self.valid_from or old_instance.valid_until != self.valid_until:
                    UserOrganizationMembershipEvent.objects.create(
                        membership=self, 
                        action="VALIDITY_CHANGED", 
                        performed_by=None,
                        metadata={
                            "old_valid_from": str(old_instance.valid_from), 
                            "old_valid_until": str(old_instance.valid_until),
                            "new_valid_from": str(self.valid_from),
                            "new_valid_until": str(self.valid_until)
                        }
                    )
                    
    def delete(self, *args, **kwargs):
        """
        Intercepta delete() para forzar eliminación lógica.
        """
        self.status = self.Status.DELETED
        self.save()

    def __str__(self):
        return f"{self.user} - {self.organization} ({self.organization_role})"
