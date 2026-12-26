# Mi platform\datasource\models\__init__.py ayuda a importar 
# fácilmente los modelos relacionados con el dominio de datos y las 
# fuentes de datos. Al importar este módulo, se cargarán automáticamente 
# todos los modelos definidos en los archivos individuales dentro de la
# aplicación.
from core.models.artifact import Artifact
from core.models.artifactRelation import ArtifactRelation
from core.models.artifactRole import ArtifactRole
from core.models.classification import Classification, ClassificationOption, DataSourceClassification, DataSourceFieldClassification
from core.models.contributionRole import ContributionRole
from core.models.dataDomain import DataDomain
from core.models.dataSource import DataSource
from core.models.dataSourceAccessEvent import DataSourceAccessEvent
from core.models.dataSourceAttachment import DataSourceAttachment, DataSourceAttachmentVersion
from core.models.dataSourceContribution import DataSourceContribution
from core.models.dataSourceDomain import DataSourceDomain
from core.models.dataSourceField import DataSourceField
from core.models.dataSourceOrganization import DataSourceOrganization
from core.models.dataSourcePermissionEvent import DataSourcePermissionEvent
from core.models.dataSourcePermissionGrant import DataSourcePermissionGrant
from core.models.dataSourceRelation import DataSourceRelation
from core.models.dataSourceResponsibilityAssignment import DataSourceResponsibilityAssignment
from core.models.dataSourceStructure import DataSourceStructure
from core.models.dataSourceType import DataSourceType
from core.models.governanceRole import GovernanceRole
from core.models.governanceGroup import GovernanceGroup
from core.models.governanceGroupMember import GovernanceGroupMember
from core.models.licence import Licence
from core.models.organization import Organization
from core.models.organizationRole import OrganizationRole
from core.models.tag import Tag
from core.models.user import User
from core.models.userOrganizationMembership import UserOrganizationMembership
from core.models.userOrganizationMembershipEvent import UserOrganizationMembershipEvent
from core.models.accessGroup import AccessGroup
from core.models.accessGroupMember import AccessGroupMember
from core.models.accessGroupMemberEvent import AccessGroupMemberEvent
from core.models.visibilityLevel import VisibilityLevel
from core.models.glossary import Glossary
from core.models.glossaryTerm import GlossaryTerm
# from core.models.accessGrant import AccessGrant
from core.models.publicShareLink import PublicShareLink

from core.models.artifactAttachment import ArtifactAttachment, ArtifactAttachmentVersion

from core.models.technicalAssetType import TechnicalAssetType
from core.models.technicalAssetSpecification import TechnicalAssetSpecification
from core.models.technicalAsset import TechnicalAsset
from core.models.deploymentEnvironment import DeploymentEnvironment
from core.models.dataSourceLocation import DataSourceLocation
from core.models.rlProbeNode import RLProbeNode
from core.models.probeEnrollmentToken import ProbeEnrollmentToken
from core.models.dataSourceProbeLink import DataSourceProbeLink
from core.models.dataSourceProbeUser import DataSourceProbeUser
from core.models.dataSourceStructureSnapshot import DataSourceStructureSnapshot
from core.models.schemaConflict import SchemaConflict
from core.models.dataSourceHealthMetric import DataSourceHealthMetric
from core.models.dataQualityMetric import DataQualityMetric
