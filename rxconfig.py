import reflex as rx

config = rx.Config(
    app_name="cronograma_actividades",
    plugins=[
        rx.plugins.SitemapPlugin(),
        rx.plugins.TailwindV4Plugin(),
    ]
)