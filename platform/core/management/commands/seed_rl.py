from django.core.management.base import BaseCommand
from django.db import transaction
from core.models import (
    Licence,
    VisibilityLevel,
    Classification,
    ClassificationOption,
    Tag,
    GovernanceRole,
    ContributionRole,
    ArtifactRole
)

class Command(BaseCommand):
    help = "Carga incremental de datos semilla para catálogos y referencias."

    def add_arguments(self, parser):
        parser.add_argument('--catalogs', action='store_true', help='Carga metadatos base.')
        parser.add_argument('--dry-run', action='store_true', help='Simula la carga sin persistir.')

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        catalogs = options['catalogs']
        
        self.report = {
            'Licence': {'created': 0, 'updated': 0},
            'VisibilityLevel': {'created': 0, 'updated': 0},
            'Classification': {'created': 0, 'updated': 0},
            'ClassificationOption': {'created': 0, 'updated': 0},
            'Tag': {'created': 0, 'updated': 0},
            'GovernanceRole': {'created': 0, 'updated': 0},
            'ContributionRole': {'created': 0, 'updated': 0},
            'ArtifactRole': {'created': 0, 'updated': 0},
        }

        try:
            with transaction.atomic():
                if catalogs:
                    self._seed_catalogs()
                
                if dry_run:
                    transaction.set_rollback(True)
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Error durante la carga: {str(e)}"))
            if dry_run:
                self.stdout.write(self.style.WARNING("La transacción falló. Rolled back."))
            raise e

        self._print_report(dry_run)

    def _seed_catalogs(self):
        # Licence
        licences = [
            {"code": "MIT", "defaults": {"name": "MIT License", "description": "Licencia MIT"}},
            {"code": "APACHE-2.0", "defaults": {"name": "Apache License 2.0", "description": "Licencia Apache 2.0"}},
            {"code": "CC-BY-4.0", "defaults": {"name": "Creative Commons CC-BY 4.0", "description": "Reutilización con atribución"}},
            {"code": "INTERNAL_USE", "defaults": {"name": "Uso interno institucional", "description": "Exclusivo para la institución"}},
            {"code": "RESTRICTED_USE", "defaults": {"name": "Uso restringido", "description": "Acceso fuertemente controlado"}},
            {"code": "PROPRIETARY", "defaults": {"name": "Propiedad institucional", "description": "Código y datos cerrados"}},
        ]
        self._load_by_code(Licence, licences)

        # VisibilityLevel (debe coincidir con PUB, INT, IOR, RSI, RES)
        vis_levels = [
            {"code": "PUB", "defaults": {"name": "Público", "description": "Visible para cualquier usuario (incluye anónimos)."}},
            {"code": "INT", "defaults": {"name": "Interno", "description": "Visible para cualquier usuario autenticado."}},
            {"code": "IOR", "defaults": {"name": "Interno a la organización", "description": "Visible solo para usuarios de la organización dueña."}},
            {"code": "RSI", "defaults": {"name": "Restringido a involucrados", "description": "Visible solo para owners, stewards y con acceso explícito."}},
            {"code": "RES", "defaults": {"name": "Restringido", "description": "Nivel más restrictivo. Visible solo para usuarios específicos."}},
        ]
        self._load_by_code(VisibilityLevel, vis_levels)

        # Classification & ClassificationOption
        classifications = [
            {
                "code": "SENSITIVITY", "name": "Sensibilidad", "is_multivalue": False, "sort_order": 1,
                "description": "Evalúa el nivel de reserva o exposición pública que pueden tener los datos, determinando quién puede acceder a ellos dentro y fuera de la institución.",
                "options": [
                    {"code": "PUB", "name": "Pública", "sort_order": 1, "description": "Información de libre acceso, publicable sin restricciones. No supone riesgo institucional."},
                    {"code": "INT", "name": "Interna", "sort_order": 2, "description": "Información para uso general de colaboradores de la institución. No debe ser compartida al exterior."},
                    {"code": "CONF", "name": "Confidencial", "sort_order": 3, "description": "Información sensible cuyo acceso está restringido a roles específicos o áreas delimitadas. Su filtración implica riesgo."},
                    {"code": "RES", "name": "Reservada", "sort_order": 4, "description": "Nivel máximo de reserva. Visible exclusivamente para los dueños o la alta dirección debido a su impacto crítico legal o estratégico."},
            ]},
            {
                "code": "CRITICALITY", "name": "Criticidad", "is_multivalue": False, "sort_order": 2,
                "description": "Indica el impacto en la operación del negocio si el activo de datos sufre una caída, corrupción o pérdida de calidad.",
                "options": [
                    {"code": "LOW", "name": "Baja", "sort_order": 1, "description": "Si los datos fallan, no hay impacto operativo. Puede resolverse en días sin afectar a usuarios."},
                    {"code": "MED", "name": "Media", "sort_order": 2, "description": "Un problema degrada procesos no core. Debe resolverse durante el día hábil."},
                    {"code": "HIGH", "name": "Alta", "sort_order": 3, "description": "Su indisponibilidad afecta procesos core del negocio. Requiere respuesta en horas."},
                    {"code": "CRIT", "name": "Crítica", "sort_order": 4, "description": "Impacto sistémico masivo, pérdida financiera o regulatoria inmediata. Requiere resolución 24/7 de alta prioridad."},
            ]},
            {
                "code": "DATA_TYPE", "name": "Tipo de información", "is_multivalue": True, "sort_order": 3,
                "description": "Clasifica el activo según el modelo de datos arquitectónico al que pertenece.",
                "options": [
                    {"code": "OP", "name": "Operacional", "sort_order": 1, "description": "Datos transaccionales vivos, generados en el día a día por las aplicaciones (OLTP)."},
                    {"code": "AN", "name": "Analítica", "sort_order": 2, "description": "Datos históricos y transformados, optimizados para reportería o modelos predictivos (OLAP)."},
                    {"code": "MST", "name": "Maestra", "sort_order": 3, "description": "Entidades core de negocio (ej. Cliente, Producto, Proveedor) estandarizadas y compartidas (MDM)."},
                    {"code": "REF", "name": "Referencial", "sort_order": 4, "description": "Datos de diccionario estáticos o de bajo cambio (ej. códigos de país, monedas, catálogos internos)."},
            ]},
            {
                "code": "PII", "name": "Datos personales", "is_multivalue": False, "sort_order": 4,
                "description": "Indica explícitamente si el conjunto contiene Información Personal Identificable (PII) bajo leyes de protección de datos.",
                "options": [
                    {"code": "NONE", "name": "No contiene", "sort_order": 1, "description": "El activo es netamente numérico, técnico o ha sido completamente anonimizado."},
                    {"code": "MAYBE", "name": "Puede contener", "sort_order": 2, "description": "Dataset no perfilado aún o que tiene campos libres que podrían contener datos personales."},
                    {"code": "YES", "name": "Contiene datos personales", "sort_order": 3, "description": "Incluye campos que permiten identificar a una persona (RUT, nombre, correo, teléfono)."},
                    {"code": "SENSITIVE", "name": "Contiene datos sensibles", "sort_order": 4, "description": "Incluye datos amparados por leyes especiales (salud, afiliación sindical, origen racial, biometría)."},
            ]},
            {
                "code": "MATURITY", "name": "Madurez", "is_multivalue": False, "sort_order": 5,
                "description": "Evalúa la madurez de los datos según el patrón Medallion Architecture, indicando su nivel de refinamiento y confiabilidad.",
                "options": [
                    {"code": "BRONZE", "name": "Bronze", "sort_order": 1, "description": "Datos obtenidos directamente desde sistemas fuente con transformaciones mínimas."},
                    {"code": "SILVER", "name": "Silver", "sort_order": 2, "description": "Datos consolidados, limpiados y validados mediante procesos de integración."},
                    {"code": "GOLD", "name": "Gold", "sort_order": 3, "description": "Datos certificados y preparados para consumo analítico, reportabilidad y toma de decisiones."},
            ]}
        ]
        for c in classifications:
            opts = c.pop("options")
            obj, created = Classification.objects.update_or_create(
                code=c["code"],
                defaults={
                    "name": c["name"],
                    "description": c.get("description", ""),
                    "is_multivalue": c["is_multivalue"],
                    "sort_order": c["sort_order"],
                }
            )
            self._update_report('Classification', created)
            
            for o in opts:
                o_obj, o_created = ClassificationOption.objects.update_or_create(
                    classification=obj,
                    code=o["code"],
                    defaults={
                        "name": o["name"],
                        "description": o.get("description", ""),
                        "sort_order": o["sort_order"],
                    }
                )
                self._update_report('ClassificationOption', o_created)

        # Tag
        tags = [
            {"name": "api", "defaults": {"description": "Expuesto vía API"}},
            {"name": "base-de-datos", "defaults": {"description": "Motor de BD relacional o NoSQL"}},
            {"name": "dashboard", "defaults": {"description": "Panel de control visual"}},
            {"name": "etl", "defaults": {"description": "Proceso de Extracción, Transformación y Carga"}},
            {"name": "reporte", "defaults": {"description": "Reporte analítico u operativo"}},
            {"name": "finanzas", "defaults": {"description": "Ámbito financiero"}},
            {"name": "personas", "defaults": {"description": "Ámbito de RRHH o clientes"}},
            {"name": "operaciones", "defaults": {"description": "Ámbito operativo"}},
            {"name": "tiempo-real", "defaults": {"description": "Datos en tiempo real / streaming"}},
        ]
        self._load_by_name(Tag, tags)

        # GovernanceRole
        gov_roles = [
            {"code": "DATA_OWNER", "defaults": {"name": "Data Owner", "description": "Responsable de negocio"}},
            {"code": "DATA_STEWARD", "defaults": {"name": "Data Steward", "description": "Responsable operativo"}},
            {"code": "DATA_CUSTODIAN", "defaults": {"name": "Data Custodian", "description": "Responsable técnico"}},
        ]
        self._load_by_code(GovernanceRole, gov_roles)

        # ContributionRole
        contrib_roles = [
            {"code": "AUTHOR", "defaults": {"name": "Autor", "description": "Creador principal del contenido o pipeline"}},
            {"code": "REVIEWER", "defaults": {"name": "Revisor", "description": "Persona que audita o aprueba cambios"}},
            {"code": "MAINTAINER", "defaults": {"name": "Mantenedor", "description": "Soporte técnico y mantención"}},
        ]
        self._load_by_code(ContributionRole, contrib_roles)

        # ArtifactRole (Only has name and description)
        artifact_roles = [
            {"name": "Productor", "defaults": {"description": "Genera o ingesta el activo de datos"}},
            {"name": "Consumidor", "defaults": {"description": "Lee o utiliza el activo de datos"}},
            {"name": "Transformador", "defaults": {"description": "Modifica o enriquece el activo de datos"}},
        ]
        self._load_by_name(ArtifactRole, artifact_roles)

    def _load_by_code(self, model, data_list):
        for data in data_list:
            obj, created = model.objects.update_or_create(
                code=data["code"],
                defaults=data.get("defaults", {})
            )
            self._update_report(model.__name__, created)

    def _load_by_name(self, model, data_list):
        for data in data_list:
            obj, created = model.objects.update_or_create(
                name=data["name"],
                defaults=data.get("defaults", {})
            )
            self._update_report(model.__name__, created)

    def _update_report(self, model_name, created):
        if created:
            self.report[model_name]['created'] += 1
        else:
            self.report[model_name]['updated'] += 1

    def _print_report(self, dry_run):
        self.stdout.write(self.style.SUCCESS("\n## [RL SEED]"))
        self.stdout.write(f"\n## {'Modelo'.ljust(25)} {'Creados'.ljust(10)} {'Actualizados'}")
        for model_name, counts in self.report.items():
            self.stdout.write(
                f"{model_name.ljust(25)} "
                f"{str(counts['created']).ljust(10)} "
                f"{str(counts['updated'])}"
            )
        self.stdout.write("-" * 38)
        self.stdout.write(f"\nModo Dry Run: {dry_run}\n")
