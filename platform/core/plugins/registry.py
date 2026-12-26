from __future__ import annotations

from dataclasses import dataclass
from importlib import import_module
from typing import Callable

from django.conf import settings


@dataclass(frozen=True)
class MenuItem:
    """Elemento de menú extensible registrado por un plugin."""

    id: str
    label: str
    url_name: str
    icon: str = ""
    section: str = "main"
    order: int = 100


@dataclass(frozen=True)
class TabItem:
    """Pestaña extensible registrada por un plugin para vistas de detalle."""

    id: str
    label: str
    template_name: str
    target: str = "datasource_detail"
    order: int = 100


@dataclass(frozen=True)
class ApiExtension:
    """Extensión de rutas API registrada por un plugin."""

    prefix: str
    urlconf: str
    name: str = ""


class MenuRegistry:
    """Registro centralizado de ítems de menú aportados por plugins."""

    def __init__(self) -> None:
        self._items: dict[str, MenuItem] = {}

    def register(self, item: MenuItem) -> MenuItem:
        self._items[item.id] = item
        return item

    def all(self, section: str | None = None) -> list[MenuItem]:
        items = self._items.values()
        if section is not None:
            items = [item for item in items if item.section == section]
        return sorted(items, key=lambda item: (item.order, item.id))

    def clear(self) -> None:
        self._items.clear()


class TabRegistry:
    """Registro centralizado de pestañas de UI aportadas por plugins."""

    def __init__(self) -> None:
        self._items: dict[tuple[str, str], TabItem] = {}

    def register(self, item: TabItem) -> TabItem:
        self._items[(item.target, item.id)] = item
        return item

    def all(self, target: str | None = None) -> list[TabItem]:
        items = self._items.values()
        if target is not None:
            items = [item for item in items if item.target == target]
        return sorted(items, key=lambda item: (item.order, item.id))

    def clear(self) -> None:
        self._items.clear()


class ApiRegistry:
    """Registro centralizado de extensiones de endpoints API."""

    def __init__(self) -> None:
        self._extensions: dict[str, ApiExtension] = {}

    def register(self, extension: ApiExtension) -> ApiExtension:
        self._extensions[extension.prefix] = extension
        return extension

    def all(self) -> list[ApiExtension]:
        return sorted(self._extensions.values(), key=lambda ext: ext.prefix)

    def clear(self) -> None:
        self._extensions.clear()


class PluginRegistry:
    """
    Orquestador del sistema de plugins de RL Catalog.

    Permite registrar plugins desde código o mediante `settings.RL_PLUGINS`
    de forma idempotente, exponiendo registros de menús, pestañas y APIs.
    """

    menus = MenuRegistry()
    tabs = TabRegistry()
    apis = ApiRegistry()
    _loaded_plugins: set[str] = set()

    @classmethod
    def _resolve_plugin_key(cls, plugin: str | Callable) -> str:
        if isinstance(plugin, str):
            return plugin
        module = getattr(plugin, "__module__", "")
        qualname = getattr(plugin, "__qualname__", getattr(plugin, "__name__", repr(plugin)))
        return f"{module}.{qualname}" if module else qualname

    @classmethod
    def register_plugin(cls, plugin: str | Callable) -> bool:
        """
        Registra un plugin de forma idempotente.

        `plugin` puede ser:
        - Un string con ruta de módulo (ej. 'mi_app.plugin') o 'modulo:funcion'.
        - Un callable que recibe `PluginRegistry` (o sin argumentos).
        - Un módulo/objeto que expone `register(registry)`.

        Retorna True si se cargó en esta llamada, False si ya estaba cargado.
        """
        key = cls._resolve_plugin_key(plugin)
        if key in cls._loaded_plugins:
            return False

        target = plugin
        if isinstance(plugin, str):
            if ":" in plugin:
                module_path, attr_name = plugin.split(":", 1)
                module = import_module(module_path)
                target = getattr(module, attr_name)
            else:
                target = import_module(plugin)

        if hasattr(target, "register") and callable(target.register):
            target.register(cls)
        elif callable(target):
            try:
                target(cls)
            except TypeError:
                target()
        else:
            raise TypeError(f"Plugin '{key}' must be callable or expose a register(registry) function.")

        cls._loaded_plugins.add(key)
        return True

    @classmethod
    def load_from_settings(cls) -> list[str]:
        """
        Carga idempotente de plugins declarados en `settings.RL_PLUGINS`.
        """
        configured = getattr(settings, "RL_PLUGINS", [])
        loaded_now: list[str] = []
        for plugin in configured:
            if cls.register_plugin(plugin):
                loaded_now.append(cls._resolve_plugin_key(plugin))
        return loaded_now

    @classmethod
    def clear(cls) -> None:
        cls.menus.clear()
        cls.tabs.clear()
        cls.apis.clear()
        cls._loaded_plugins.clear()
