from __future__ import annotations

import re
import html
import markdown
import bleach


def render_markdown_safe(content: str) -> str:
    """
    Convierte texto en Markdown a HTML sanitizado, apto para renderizar en Jinja
    usando el filtro `|safe`.

    Flujo:
        Markdown crudo -> HTML -> limpieza/sanitización -> HTML seguro

    Objetivo:
        Permitir que el contenido guardado en Markdown tenga formato enriquecido
        (títulos, listas, negritas, tablas, bloques de código, enlaces, etc.)
        sin exponer la aplicación a HTML peligroso o ataques XSS.

    Parámetros
    ----------
    content : str
        Texto de entrada en formato Markdown.

    Retorna
    -------
    str
        HTML sanitizado y listo para ser renderizado en una plantilla Jinja.

    Notas
    -----
    - Esta función NO devuelve Markup de Jinja/MarkupSafe.
      Devuelve un `str` normal para que el template decida explícitamente
      cuándo renderizarlo con `|safe`.
    - Se permiten solo ciertas etiquetas y atributos HTML.
    - Si el Markdown incluye HTML crudo peligroso, este será eliminado o limpiado.
    - Se habilitan extensiones comunes de Markdown:
        * fenced_code: bloques de código con ```
        * tables: tablas estilo Markdown
        * nl2br: saltos de línea a <br>
        * sane_lists: mejora el comportamiento de listas

    Ejemplo
    -------
    >>> texto = '''
    ... ## Título
    ...
    ... Texto con **negrita** y [link](https://example.com).
    ... <script>alert("xss")</script>
    ... '''
    >>> html = render_markdown_safe(texto)
    >>> print(html)

    Uso en Flask/Jinja
    ------------------
    En Python:
        html_description = render_markdown_safe(description_markdown)

    En el template:
        {{ html_description | safe }}

    Advertencia
    -----------
    Aunque esta función sanitiza HTML, conviene revisar periódicamente
    la lista de etiquetas y atributos permitidos según las necesidades
    reales de tu proyecto.
    """
    # 1. Convertir Markdown a HTML
    raw_html = markdown.markdown(
        content or "",
        extensions=[
            "fenced_code",
            "tables",
            "nl2br",
            "sane_lists",
        ],
    )

    # 2. Lista blanca de etiquetas permitidas
    allowed_tags = [
        "p",
        "br",
        "hr",
        "strong",
        "b",
        "em",
        "i",
        "u",
        "s",
        "ul",
        "ol",
        "li",
        "blockquote",
        "code",
        "pre",
        "h1",
        "h2",
        "h3",
        "h4",
        "h5",
        "h6",
        "table",
        "thead",
        "tbody",
        "tr",
        "th",
        "td",
        "a",
    ]

    # 3. Atributos permitidos por etiqueta
    allowed_attributes = {
        "a": ["href", "title", "target", "rel"],
        "th": ["colspan", "rowspan"],
        "td": ["colspan", "rowspan"],
    }

    # 4. Protocolos permitidos en links
    allowed_protocols = ["http", "https", "mailto"]

    # 5. Sanitizar HTML
    clean_html = bleach.clean(
        raw_html,
        tags=allowed_tags,
        attributes=allowed_attributes,
        protocols=allowed_protocols,
        strip=True,
    )

    # 6. Convertir enlaces detectados en texto plano a links
    #    y asegurar atributos seguros en links ya existentes
    clean_html = bleach.linkify(clean_html)

    return clean_html


def render_markdown_bootstrap(content: str) -> str:
    """
    Convierte un texto en Markdown a HTML sanitizado, permitiendo además
    una pequeña sintaxis personalizada para renderizar componentes de Bootstrap.

    Esta función está pensada para escenarios tipo CMS donde:
    - el contenido se guarda como Markdown,
    - se quiere enriquecer con algunos componentes visuales,
    - y se necesita mantener control de seguridad.

    Componentes soportados
    ----------------------
    1) Botones
       Sintaxis:
           [btn:Texto](https://example.com){primary}
           [btn:Ir al panel](/dashboard){success}
           [btn:Abrir modal](#){outline-secondary}

    2) Alerts
       Sintaxis:
           :::alert{warning}
           Este es un mensaje importante
           :::

           :::alert{success}
           Operación completada correctamente
           :::

    3) Badges
       Sintaxis:
           [badge:Nuevo]{success}
           [badge:Beta]{warning}
           [badge:Privado]{dark}

    Flujo
    -----
    1. Convierte directivas personalizadas a HTML Bootstrap.
    2. Convierte el resto del texto Markdown a HTML.
    3. Sanitiza el HTML resultante con bleach.
    4. Devuelve un string listo para usar con `|safe` en Jinja.

    Parámetros
    ----------
    content : str
        Texto fuente en Markdown con soporte de directivas Bootstrap.

    Retorna
    -------
    str
        HTML sanitizado.

    Seguridad
    ---------
    - No se debe usar `|safe` directamente sobre contenido no procesado.
    - Esta función aplica sanitización con una lista blanca de etiquetas,
      atributos y protocolos permitidos.
    - Solo permite clases Bootstrap generadas por esta propia función o
      presentes en atributos `class` de etiquetas permitidas.

    Ejemplo
    -------
    >>> texto = '''
    ... ## Acciones
    ...
    ... [btn:Ver reporte](/reportes){primary}
    ...
    ... :::alert{info}
    ... Este módulo está en pruebas.
    ... :::
    ...
    ... Estado: [badge:Beta]{warning}
    ... '''
    >>> html = render_markdown_bootstrap(texto)

    Uso con Jinja
    -------------
    En Python:
        description_html = render_markdown_bootstrap(description_markdown)

    En Jinja:
        {{ description_html | safe }}

    Extensión futura
    ----------------
    Puedes agregar nuevos componentes creando nuevas funciones internas
    de transformación antes de pasar el texto a `markdown.markdown()`.
    """
    content = content or ""

    # Paso 1: transformar directivas personalizadas a HTML Bootstrap
    content = _replace_bootstrap_alerts(content)
    content = _replace_bootstrap_buttons(content)
    content = _replace_bootstrap_badges(content)

    # Paso 2: Markdown -> HTML
    raw_html = markdown.markdown(
        content,
        extensions=[
            "fenced_code",
            "tables",
            "nl2br",
            "sane_lists",
        ],
    )

    # Paso 3: sanitización
    allowed_tags = [
        "p",
        "br",
        "hr",
        "strong",
        "b",
        "em",
        "i",
        "u",
        "s",
        "ul",
        "ol",
        "li",
        "blockquote",
        "code",
        "pre",
        "h1",
        "h2",
        "h3",
        "h4",
        "h5",
        "h6",
        "table",
        "thead",
        "tbody",
        "tr",
        "th",
        "td",
        "a",
        "span",
        "div",
    ]

    allowed_attributes = {
        "a": ["href", "title", "target", "rel", "class"],
        "div": ["class", "role"],
        "span": ["class"],
        "th": ["colspan", "rowspan"],
        "td": ["colspan", "rowspan"],
        "code": ["class"],
        "pre": ["class"],
    }

    allowed_protocols = ["http", "https", "mailto"]

    clean_html = bleach.clean(
        raw_html,
        tags=allowed_tags,
        attributes=allowed_attributes,
        protocols=allowed_protocols,
        strip=True,
    )

    clean_html = bleach.linkify(clean_html)

    return clean_html


def _replace_bootstrap_buttons(text: str) -> str:
    """
    Reemplaza botones con sintaxis:
        [btn:Texto](url){variant}

    Ejemplo:
        [btn:Ir al panel](/dashboard){primary}
    """

    allowed_variants = {
        "primary",
        "secondary",
        "success",
        "danger",
        "warning",
        "info",
        "light",
        "dark",
        "link",
        "outline-primary",
        "outline-secondary",
        "outline-success",
        "outline-danger",
        "outline-warning",
        "outline-info",
        "outline-light",
        "outline-dark",
    }

    pattern = re.compile(
        r"\[btn:(?P<label>[^\]]+)\]\((?P<href>[^)]+)\)\{(?P<variant>[^}]+)\}"
    )

    def repl(match: re.Match[str]) -> str:
        label = html.escape(match.group("label").strip())
        href = html.escape(match.group("href").strip(), quote=True)
        variant = match.group("variant").strip()

        if variant not in allowed_variants:
            variant = "primary"

        return (
            f'<a href="{href}" class="btn btn-{variant}" '
            f'target="_self" rel="noopener noreferrer">{label}</a>'
        )

    return pattern.sub(repl, text)


def _replace_bootstrap_badges(text: str) -> str:
    """
    Reemplaza badges con sintaxis:
        [badge:Texto]{variant}

    Ejemplo:
        [badge:Beta]{warning}
    """

    allowed_variants = {
        "primary",
        "secondary",
        "success",
        "danger",
        "warning",
        "info",
        "light",
        "dark",
    }

    pattern = re.compile(
        r"\[badge:(?P<label>[^\]]+)\]\{(?P<variant>[^}]+)\}"
    )

    def repl(match: re.Match[str]) -> str:
        label = html.escape(match.group("label").strip())
        variant = match.group("variant").strip()

        if variant not in allowed_variants:
            variant = "secondary"

        return f'<span class="badge text-bg-{variant}">{label}</span>'

    return pattern.sub(repl, text)


def _replace_bootstrap_alerts(text: str) -> str:
    """
    Reemplaza alerts con sintaxis de bloque:

        :::alert{warning}
        Mensaje importante
        :::

    Nota:
    - El contenido interno puede seguir teniendo Markdown.
    - Esta transformación ocurre antes del parseo Markdown.
    """

    allowed_variants = {
        "primary",
        "secondary",
        "success",
        "danger",
        "warning",
        "info",
        "light",
        "dark",
    }

    pattern = re.compile(
        r":::alert\{(?P<variant>[^}]+)\}\n(?P<body>.*?)\n:::",
        re.DOTALL,
    )

    def repl(match: re.Match[str]) -> str:
        variant = match.group("variant").strip()
        body = match.group("body").strip()

        if variant not in allowed_variants:
            variant = "info"

        # No escapamos body aquí porque todavía debe pasar por Markdown
        return f'\n<div class="alert alert-{variant}" role="alert">\n{body}\n</div>\n'

    return pattern.sub(repl, text)