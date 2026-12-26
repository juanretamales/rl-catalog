"""
Vistas transversales de la API.

Incluye:
- Autenticación Knox.
- Perfil del usuario autenticado.
- Endpoints auxiliares no CRUD.
"""

from django.contrib.auth import login

from drf_spectacular.openapi import AutoSchema
from drf_spectacular.utils import (
    OpenApiParameter,
    OpenApiResponse,
    OpenApiTypes,
    extend_schema,
)
from knox.views import LogoutAllView as KnoxLogoutAllView
from knox.views import LogoutView as KnoxLogoutView
from rest_framework import permissions, status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from api.permissions import IsStaffOrReadOnly
from api.serializers import (
    DataDomainSerializer,
    LoginSerializer,
    OrganizationSerializer,
    TagSerializer,
    UserSerializer,
)
from core.models import DataDomain, Organization, Tag, User


# =============================================================================
# ViewSets legacy/transversales
# =============================================================================

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsStaffOrReadOnly]
    schema = AutoSchema()


class TagViewSet(viewsets.ModelViewSet):
    queryset = Tag.objects.all()
    serializer_class = TagSerializer
    permission_classes = [IsStaffOrReadOnly]
    schema = AutoSchema()


class OrganizationViewSet(viewsets.ModelViewSet):
    queryset = Organization.objects.all()
    serializer_class = OrganizationSerializer
    permission_classes = [IsStaffOrReadOnly]
    schema = AutoSchema()


class DataDomainViewSet(viewsets.ModelViewSet):
    queryset = DataDomain.objects.all()
    serializer_class = DataDomainSerializer
    permission_classes = [IsStaffOrReadOnly]
    schema = AutoSchema()


# =============================================================================
# Auth
# =============================================================================

class LoginView(APIView):
    """
    Autentica un usuario y retorna un token Knox.
    """

    permission_classes = [permissions.AllowAny]

    @extend_schema(
        tags=["auth"],
        request=LoginSerializer,
        responses={
            200: OpenApiResponse(
                description="Login exitoso. Retorna usuario autenticado y token."
            )
        },
        summary="Login",
        description="Autentica un usuario y retorna un token.",
    )
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data["user"]
        login(request, user)

        instance, token = user.auth_token_set.create()

        return Response(
            {
                "user": {
                    "id": user.id,
                    "username": user.get_username(),
                    "email": user.email,
                    "first_name": user.first_name,
                    "second_name": getattr(user, "second_name", None),
                    "father_lastname": getattr(user, "father_lastname", None),
                    "mother_lastname": getattr(user, "mother_lastname", None),
                    "is_staff": user.is_staff,
                    "is_superuser": user.is_superuser,
                },
                "token": {
                    "value": token,
                    "expires_at": instance.expiry,
                },
            },
            status=status.HTTP_200_OK,
        )


class LogoutView(KnoxLogoutView):
    """
    Cierra la sesión actual eliminando el token activo.
    """

    @extend_schema(
        tags=["auth"],
        request=None,
        responses={204: OpenApiResponse(description="Logout exitoso.")},
        summary="Logout",
        description="Elimina el token actualmente utilizado.",
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class LogoutAllView(KnoxLogoutAllView):
    """
    Cierra todas las sesiones del usuario autenticado.
    """

    @extend_schema(
        tags=["auth"],
        request=None,
        responses={204: OpenApiResponse(description="Todos los tokens fueron eliminados.")},
        summary="Logout all",
        description="Elimina todos los tokens del usuario autenticado.",
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class MeView(APIView):
    """
    Retorna información básica del usuario autenticado.
    """

    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=["auth"],
        responses=UserSerializer,
        summary="Current user details",
        description="Retorna información básica del usuario autenticado.",
    )
    def get(self, request):
        user = request.user

        return Response(
            {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "first_name": user.first_name,
                "second_name": getattr(user, "second_name", None),
                "father_lastname": getattr(user, "father_lastname", None),
                "mother_lastname": getattr(user, "mother_lastname", None),
                "is_staff": user.is_staff,
                "is_superuser": user.is_superuser,
            },
            status=status.HTTP_200_OK,
        )


# =============================================================================
# Organization helpers
# =============================================================================

class OrganizationTreeView(APIView):
    """
    Retorna organizaciones ordenadas jerárquicamente.
    """

    permission_classes = [permissions.AllowAny]

    @extend_schema(
        tags=["organizations"],
        parameters=[
            OpenApiParameter(
                name="organization_id",
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY,
                required=False,
                description="ID de la organización raíz desde donde obtener descendientes.",
            ),
            OpenApiParameter(
                name="include_self",
                type=OpenApiTypes.BOOL,
                location=OpenApiParameter.QUERY,
                required=False,
                description="Si es true, incluye la organización raíz en la respuesta.",
            ),
            OpenApiParameter(
                name="max_depth",
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY,
                required=False,
                description="Profundidad máxima a recorrer. Por defecto 10.",
            ),
        ],
        responses=OrganizationSerializer(many=True),
        summary="Árbol de organizaciones",
        description=(
            "Retorna organizaciones en orden jerárquico. "
            "Si se envía organization_id, devuelve los descendientes de esa organización."
        ),
    )
    def get(self, request):
        queryset = Organization.objects.all()

        if not request.user.is_authenticated or not request.user.is_staff:
            queryset = queryset.filter(
                is_public=True,
                status=Organization.Status.ACTIVE,
            )

        organization_id = request.query_params.get("organization_id")
        include_self = str(
            request.query_params.get("include_self", "false")
        ).lower() in ("true", "1", "yes")

        try:
            max_depth = int(request.query_params.get("max_depth", 10))
        except ValueError:
            return Response(
                {"detail": "max_depth debe ser un entero."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        organizations = list(queryset.order_by("id"))

        organizations_by_parent = {}
        organizations_by_id = {}

        for organization in organizations:
            organizations_by_id[organization.id] = organization
            organizations_by_parent.setdefault(
                organization.parent_id,
                [],
            ).append(organization)

        ordered_organizations = []

        def add_children(parent_id=None, depth=0):
            if depth > max_depth:
                return

            for organization in organizations_by_parent.get(parent_id, []):
                organization.tree_depth = depth
                ordered_organizations.append(organization)
                add_children(organization.id, depth + 1)

        if organization_id is not None:
            try:
                organization_id = int(organization_id)
            except ValueError:
                return Response(
                    {"detail": "organization_id debe ser un entero."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            root = organizations_by_id.get(organization_id)
            if root is None:
                return Response(
                    {"detail": "Organización no encontrada."},
                    status=status.HTTP_404_NOT_FOUND,
                )

            if include_self:
                root.tree_depth = 0
                ordered_organizations.append(root)
                add_children(root.id, depth=1)
            else:
                add_children(root.id, depth=0)
        else:
            add_children(parent_id=None, depth=0)

        serializer = OrganizationSerializer(ordered_organizations, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

class GlobalSearchAPIView(APIView):
    """
    ES: Endpoint para realizar una búsqueda global en el catálogo.
    EN: Endpoint for performing a global search across the catalog.
    """
    permission_classes = [permissions.AllowAny]

    @extend_schema(
        summary="Búsqueda global en el catálogo",
        parameters=[
            OpenApiParameter(
                name="q",
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                required=True,
                description="Término de búsqueda libre sobre DataSources, Organizaciones, Dominios y Glosario.",
            )
        ],
        responses={
            200: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Resultados agrupados con conteo total.",
            ),
            400: OpenApiResponse(description="Parámetro de consulta 'q' vacío o ausente."),
        },
        tags=["Search"],
    )
    def get(self, request, *args, **kwargs):
        query = request.query_params.get('q', '').replace('\x00', '').strip()
        if not query:
            return Response({"detail": "No query provided"}, status=status.HTTP_400_BAD_REQUEST)
            
        from django.db.models import Q
        from core.models import DataSource, DataDomain, Organization, GlossaryTerm
        from core.utils.datasource_visibility import filter_visible_datasources
        from api.serializers import DataSourceSummarySerializer
            
        results = {
            'datasources': [],
            'organizations': [],
            'domains': [],
            'glossary': [],
            'total': 0
        }
        
        # DataSources
        ds_qs = DataSource.objects.filter(
            Q(name__icontains=query) |
            Q(code__icontains=query) |
            Q(description__icontains=query)
        ).select_related('data_source_type', 'visibility_level')
        ds_qs = filter_visible_datasources(ds_qs, request.user)
        
        results['datasources'] = DataSourceSummarySerializer(ds_qs[:10], many=True).data
        
        # Organizaciones (manual map or use serializer if exists)
        org_qs = Organization.objects.filter(
            Q(name__icontains=query) |
            Q(code__icontains=query) |
            Q(description__icontains=query)
        )[:10]
        results['organizations'] = [{"code": o.code, "name": o.name} for o in org_qs]
        
        # Dominios
        domain_qs = DataDomain.objects.filter(
            Q(name__icontains=query) |
            Q(code__icontains=query) |
            Q(description__icontains=query)
        )[:10]
        results['domains'] = [{"code": d.code, "name": d.name, "icon": d.icon} for d in domain_qs]
        
        # Glosario
        glossary_qs = GlossaryTerm.objects.filter(
            Q(name__icontains=query) |
            Q(definition__icontains=query)
        ).select_related('glossary')[:10]
        results['glossary'] = [{"slug": t.slug, "term": t.name, "glossary_code": t.glossary.code} for t in glossary_qs]
        
        results['total'] = len(results['datasources']) + len(results['organizations']) + len(results['domains']) + len(results['glossary'])
        
        return Response(results, status=status.HTTP_200_OK)