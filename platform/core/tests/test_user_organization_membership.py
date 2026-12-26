import datetime
from django.test import TestCase
from django.core.exceptions import ValidationError
from django.db.utils import IntegrityError
from django.utils import timezone
from django.contrib.auth import get_user_model
from core.models import Organization
# We will import the new models here once they are exposed
from core.models import OrganizationRole, UserOrganizationMembership, UserOrganizationMembershipEvent

User = get_user_model()

class UserOrganizationMembershipTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="password")
        self.org = Organization.objects.create(code="ORG1", name="Org 1")
        self.role = OrganizationRole.objects.create(code="MEMBER", name="Member", status="ACTIVE")

    def test_create_organization_role(self):
        role = OrganizationRole.objects.create(code="MANAGER", name="Manager", status="ACTIVE")
        self.assertEqual(role.code, "MANAGER")

    def test_create_active_membership(self):
        mem = UserOrganizationMembership.objects.create(
            user=self.user,
            organization=self.org,
            organization_role=self.role,
            is_primary=True,
            status="ACTIVE"
        )
        self.assertEqual(mem.status, "ACTIVE")
        self.assertTrue(mem.is_primary)

    def test_prevent_two_active_primary_memberships(self):
        org2 = Organization.objects.create(code="ORG2", name="Org 2")
        UserOrganizationMembership.objects.create(
            user=self.user,
            organization=self.org,
            organization_role=self.role,
            is_primary=True,
            status="ACTIVE"
        )
        # Should raise exception on save or db level
        with self.assertRaises((ValidationError, IntegrityError)):
            mem2 = UserOrganizationMembership(
                user=self.user,
                organization=org2,
                organization_role=self.role,
                is_primary=True,
                status="ACTIVE"
            )
            mem2.full_clean()
            mem2.save()

    def test_allow_multiple_secondary_memberships(self):
        org2 = Organization.objects.create(code="ORG2", name="Org 2")
        UserOrganizationMembership.objects.create(
            user=self.user,
            organization=self.org,
            organization_role=self.role,
            is_primary=False,
            status="ACTIVE"
        )
        mem2 = UserOrganizationMembership.objects.create(
            user=self.user,
            organization=org2,
            organization_role=self.role,
            is_primary=False,
            status="ACTIVE"
        )
        self.assertEqual(UserOrganizationMembership.objects.filter(user=self.user).count(), 2)

    def test_allow_primary_if_previous_is_inactive(self):
        org2 = Organization.objects.create(code="ORG2", name="Org 2")
        UserOrganizationMembership.objects.create(
            user=self.user,
            organization=self.org,
            organization_role=self.role,
            is_primary=True,
            status="INACTIVE"
        )
        mem2 = UserOrganizationMembership(
            user=self.user,
            organization=org2,
            organization_role=self.role,
            is_primary=True,
            status="ACTIVE"
        )
        mem2.full_clean()
        mem2.save()
        self.assertEqual(mem2.status, "ACTIVE")

    def test_allow_primary_if_previous_is_deleted(self):
        org2 = Organization.objects.create(code="ORG2", name="Org 2")
        UserOrganizationMembership.objects.create(
            user=self.user,
            organization=self.org,
            organization_role=self.role,
            is_primary=True,
            status="DELETED"
        )
        mem2 = UserOrganizationMembership(
            user=self.user,
            organization=org2,
            organization_role=self.role,
            is_primary=True,
            status="ACTIVE"
        )
        mem2.full_clean()
        mem2.save()
        self.assertEqual(mem2.status, "ACTIVE")

    def test_expired_membership_is_not_valid(self):
        today = timezone.now().date()
        yesterday = today - datetime.timedelta(days=1)
        mem = UserOrganizationMembership.objects.create(
            user=self.user,
            organization=self.org,
            organization_role=self.role,
            is_primary=True,
            status="ACTIVE",
            valid_until=yesterday
        )
        self.assertFalse(mem.is_valid_today())

class UserOrganizationMembershipEventTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="password")
        self.org = Organization.objects.create(code="ORG1", name="Org 1")
        self.role = OrganizationRole.objects.create(code="MEMBER", name="Member", status="ACTIVE")

    def test_events_generation(self):
        # 1. CREATED
        mem = UserOrganizationMembership.objects.create(
            user=self.user,
            organization=self.org,
            organization_role=self.role,
            is_primary=False,
            status="INACTIVE"
        )
        events = mem.events.order_by('id')
        self.assertTrue(events.filter(action="CREATED").exists())
        
        # 2. ACTIVATED
        mem.status = "ACTIVE"
        mem.save()
        self.assertTrue(mem.events.filter(action="ACTIVATED").exists())

        # 3. PRIMARY_ASSIGNED
        mem.is_primary = True
        mem.save()
        self.assertTrue(mem.events.filter(action="PRIMARY_ASSIGNED").exists())

        # 4. ROLE_CHANGED
        role2 = OrganizationRole.objects.create(code="MANAGER", name="Manager", status="ACTIVE")
        mem.organization_role = role2
        mem.save()
        self.assertTrue(mem.events.filter(action="ROLE_CHANGED").exists())

        # 5. VALIDITY_CHANGED
        mem.valid_until = timezone.now().date() + datetime.timedelta(days=10)
        mem.save()
        self.assertTrue(mem.events.filter(action="VALIDITY_CHANGED").exists())

        # 6. PRIMARY_REMOVED
        mem.is_primary = False
        mem.save()
        self.assertTrue(mem.events.filter(action="PRIMARY_REMOVED").exists())

        # 7. INACTIVATED
        mem.status = "INACTIVE"
        mem.save()
        self.assertTrue(mem.events.filter(action="INACTIVATED").exists())

        # 8. DELETED
        mem.status = "DELETED"
        mem.save()
        self.assertTrue(mem.events.filter(action="DELETED").exists())
