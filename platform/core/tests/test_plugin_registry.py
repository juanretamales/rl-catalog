from django.test import override_settings

from core.plugins import (
    ApiExtension,
    MenuItem,
    PluginRegistry,
    TabItem,
)

_CALL_COUNTER = 0


def sample_settings_plugin(registry):
    global _CALL_COUNTER
    _CALL_COUNTER += 1
    registry.menus.register(
        MenuItem(
            id="plugin-home",
            label="Plugin Home",
            url_name="portal:home",
            icon="plug",
            section="plugins",
            order=10,
        )
    )
    registry.tabs.register(
        TabItem(
            id="plugin-tab",
            label="Lineage Extra",
            template_name="plugins/tab.html",
            target="datasource_detail",
            order=50,
        )
    )
    registry.apis.register(
        ApiExtension(
            prefix="plugins/sample/",
            urlconf="sample_plugin.urls",
            name="sample-plugin",
        )
    )


class TestPluginRegistry:
    def setup_method(self):
        global _CALL_COUNTER
        _CALL_COUNTER = 0
        PluginRegistry.clear()

    def teardown_method(self):
        PluginRegistry.clear()

    def test_menu_tab_and_api_registries_ordering_and_filtering(self):
        PluginRegistry.menus.register(
            MenuItem(id="b", label="B", url_name="b", section="main", order=20)
        )
        PluginRegistry.menus.register(
            MenuItem(id="a", label="A", url_name="a", section="main", order=10)
        )
        PluginRegistry.menus.register(
            MenuItem(id="c", label="C", url_name="c", section="admin", order=5)
        )

        assert [m.id for m in PluginRegistry.menus.all(section="main")] == ["a", "b"]
        assert [m.id for m in PluginRegistry.menus.all()] == ["c", "a", "b"]

        PluginRegistry.tabs.register(
            TabItem(id="t2", label="T2", template_name="t2.html", target="ds", order=30)
        )
        PluginRegistry.tabs.register(
            TabItem(id="t1", label="T1", template_name="t1.html", target="ds", order=10)
        )
        PluginRegistry.tabs.register(
            TabItem(id="t3", label="T3", template_name="t3.html", target="other", order=1)
        )

        assert [t.id for t in PluginRegistry.tabs.all(target="ds")] == ["t1", "t2"]

        PluginRegistry.apis.register(ApiExtension(prefix="z/", urlconf="z.urls", name="z"))
        PluginRegistry.apis.register(ApiExtension(prefix="a/", urlconf="a.urls", name="a"))
        assert [a.prefix for a in PluginRegistry.apis.all()] == ["a/", "z/"]

    def test_register_plugin_is_idempotent(self):
        first = PluginRegistry.register_plugin(sample_settings_plugin)
        second = PluginRegistry.register_plugin(sample_settings_plugin)

        assert first is True
        assert second is False
        assert _CALL_COUNTER == 1
        assert len(PluginRegistry.menus.all()) == 1
        assert len(PluginRegistry.tabs.all()) == 1
        assert len(PluginRegistry.apis.all()) == 1

    def test_load_from_settings_is_idempotent(self):
        plugin_path = "core.tests.test_plugin_registry:sample_settings_plugin"
        with override_settings(RL_PLUGINS=[plugin_path]):
            loaded_1 = PluginRegistry.load_from_settings()
            loaded_2 = PluginRegistry.load_from_settings()

        assert loaded_1 == [plugin_path]
        assert loaded_2 == []
        assert _CALL_COUNTER == 1
        assert [m.id for m in PluginRegistry.menus.all(section="plugins")] == ["plugin-home"]
        assert [t.id for t in PluginRegistry.tabs.all(target="datasource_detail")] == ["plugin-tab"]
        assert [a.name for a in PluginRegistry.apis.all()] == ["sample-plugin"]
