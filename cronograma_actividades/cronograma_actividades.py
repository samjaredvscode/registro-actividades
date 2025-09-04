import reflex as rx
import datetime
import plotly.graph_objects as go
from plotly.graph_objects import Figure
import io
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
import os

# Configurar matplotlib ANTES de importarlo para entornos de producción
os.environ['MPLBACKEND'] = 'Agg'
import matplotlib
matplotlib.use('Agg', force=True)  # Forzar backend sin GUI
import matplotlib.pyplot as plt
# Importar configuración de base de datos
from .database import ActivityDB, get_db, init_database, test_connection


# Configuraciones adicionales para producción
plt.ioff()  # Modo no interactivo

# Modelo de datos para una actividad (compatible con Reflex)
class Activity(rx.Base):
    id: int = 0
    fecha: str
    hora: str
    hora_fin: str
    planificadas: str
    realizadas: str
    resultados: str
    observaciones: str

class State(rx.State):
    """El estado de la aplicación."""
    
    # --- Variables de Estado ---
    activities: list[Activity] = []
    gantt_data: list[dict] = []
    db_connected: bool = False
    
    def __init__(self):
        """Inicializar estado y cargar actividades de la base de datos."""
        super().__init__()
        self.init_db_connection()
        self.load_activities_from_db()
    
    def init_db_connection(self):
        """Inicializar conexión y tablas de base de datos."""
        try:
            if test_connection():
                init_database()
                self.db_connected = True
                print("✅ Base de datos PostgreSQL conectada")
            else:
                self.db_connected = False
                print("❌ No se pudo conectar a PostgreSQL")
        except Exception as e:
            print(f"❌ Error inicializando DB: {e}")
            self.db_connected = False
    
    def load_activities_from_db(self):
        """Cargar todas las actividades desde la base de datos."""
        if not self.db_connected:
            print("⚠️  DB no conectada, usando memoria local")
            return
            
        try:
            db = get_db()
            db_activities = db.query(ActivityDB).order_by(ActivityDB.fecha.desc(), ActivityDB.hora.desc()).all()
            
            # Convertir de SQLAlchemy a Reflex Activity
            self.activities = []
            for db_activity in db_activities:
                activity = Activity(
                    id=db_activity.id,
                    fecha=db_activity.fecha,
                    hora=db_activity.hora,
                    hora_fin=db_activity.hora_fin,
                    planificadas=db_activity.planificadas,
                    realizadas=db_activity.realizadas or "",
                    resultados=db_activity.resultados or "",
                    observaciones=db_activity.observaciones or ""
                )
                self.activities.append(activity)
            
            db.close()
            self._update_gantt_data()
            print(f"✅ Cargadas {len(self.activities)} actividades desde PostgreSQL")
            
        except Exception as e:
            print(f"❌ Error cargando actividades: {e}")
            self.activities = []

    @rx.var
    def get_today_date(self) -> str:
        """Obtiene la fecha de hoy en formato ISO."""
        return datetime.date.today().isoformat()

    def _update_gantt_data(self):
        """Prepara y actualiza los datos para el gráfico Gantt."""
        from datetime import datetime
        chart_list = []
        sorted_activities = sorted(self.activities, key=lambda act: (act.fecha, act.hora))

        for i, act in enumerate(sorted_activities):
            if act.hora and act.hora_fin and act.planificadas:
                try:
                    start_time = datetime.strptime(act.hora, "%H:%M")
                    end_time = datetime.strptime(act.hora_fin, "%H:%M")
                    start_hour = start_time.hour + start_time.minute / 60.0
                    duration = (end_time - start_time).total_seconds() / 3600.0
                    
                    activity_name = f"{act.planificadas[:25]}{'...' if len(act.planificadas) > 25 else ''}"
                    time_label = f"{act.hora}-{act.hora_fin}"

                    if duration > 0:
                        chart_list.append({
                            "actividad": activity_name,
                            "inicio": round(start_hour, 2),
                            "fin": round(start_hour + duration, 2),
                            "duracion": round(duration, 2),
                            "fecha": act.fecha,
                            "hora_texto": time_label,
                            "hora_inicio": act.hora,
                            "hora_fin": act.hora_fin
                        })
                except ValueError:
                    continue
        self.gantt_data = chart_list

    @rx.var
    def has_activities(self) -> bool:
        """Verifica si hay actividades para mostrar el gráfico."""
        return len(self.activities) > 0

    @rx.var
    def plotly_gantt_figure(self) -> Figure:
        """Crea figura de Plotly Gantt idéntica al ejemplo HTML."""
        if not self.gantt_data:
            return go.Figure()
        
        colors = ["#636efa", "#EF553B", "#00cc96", "#ab63fa", "#FFA15A", "#19d3f3", "#FF6692", "#B6E880"]
        fig = go.Figure()
        
        for i, item in enumerate(self.gantt_data):
            if 8 <= item['inicio'] <= 18:
                # Formatear hora de inicio como timestamp
                fecha_base = item['fecha']
                hora_inicio = item['hora_inicio']
                start_timestamp = f"{fecha_base}T{hora_inicio}:00"
                
                # Calcular duración en milisegundos
                duration_ms = item['duracion'] * 60 * 60 * 1000
                
                # Usar índice para crear filas separadas en el eje Y
                activity_label = f"Actividad {i+1}: {item['actividad']}"
                
                fig.add_trace(go.Bar(
                    base=[start_timestamp],
                    x=[duration_ms],
                    y=[activity_label],  # Cada actividad en su propia fila
                    name=item['actividad'],
                    orientation='h',
                    marker_color=colors[i % len(colors)],
                    hovertemplate=f"Tarea={item['actividad']}<br>Inicio={item['hora_inicio']}<br>Fin={item['hora_fin']}<br>Duración={item['duracion']:.1f}h<extra></extra>",
                    showlegend=True
                ))
        
        # Configurar layout como el ejemplo HTML
        fecha_hoy = datetime.date.today().isoformat()
        fig.update_layout(
            title={
                "text": "📅 Cronograma de Actividades Diarias",
                "x": 0.5,  # Centrado
                "font": {"size": 20, "color": "#1f2937"}
            },
            xaxis={
                "type": "date",
                "title": {"text": "🕐 Hora del Día", "font": {"size": 16}},
                "tickformat": "%H:%M",
                "dtick": 3600000,
                "range": [f"{fecha_hoy}T07:00:00", f"{fecha_hoy}T20:00:00"],
                "tickfont": {"size": 12},
                "gridcolor": "rgba(255,255,255,0.8)",
                "gridwidth": 2
            },
            yaxis={
                "title": {"text": "📋 Actividades", "font": {"size": 16}},
                "autorange": "reversed",  # Primera actividad arriba
                "tickfont": {"size": 12}
            },
            barmode="overlay",
            showlegend=True,
            legend={"title": "Tareas", "tracegroupgap": 0},
            plot_bgcolor="#E5ECF6",
            paper_bgcolor="white",
            font={"color": "#2a3f5f", "size": 14},
            margin={"l": 250, "r": 100, "t": 80, "b": 60},
            template={
                "layout": {
                    "colorway": ["#636efa", "#EF553B", "#00cc96", "#ab63fa", "#FFA15A", "#19d3f3", "#FF6692", "#B6E880", "#FF97FF", "#FECB52"]
                }
            }
        )
        
        return fig

    def add_activity(self, form_data: dict):
        """Agrega una nueva actividad a la base de datos y actualiza el gráfico."""
        try:
            # Crear nueva actividad en la base de datos
            new_activity_data = {
                "fecha": form_data.get("fecha") or datetime.date.today().isoformat(),
                "hora": form_data.get("hora", ""),
                "hora_fin": form_data.get("hora_fin", ""),
                "planificadas": form_data.get("planificadas", ""),
                "realizadas": form_data.get("realizadas", "") or "N/A",
                "resultados": form_data.get("resultados", ""),
                "observaciones": form_data.get("observaciones", "")
            }
            
            if self.db_connected:
                # Guardar en base de datos
                db = get_db()
                db_activity = ActivityDB(**new_activity_data)
                db.add(db_activity)
                db.commit()
                
                # Obtener el ID generado
                db.refresh(db_activity)
                new_activity_data["id"] = db_activity.id
                db.close()
                
                print(f"✅ Actividad guardada en PostgreSQL con ID: {db_activity.id}")
            else:
                # Fallback: usar memoria local
                new_activity_data["id"] = len(self.activities) + 1
                print("⚠️  Guardando en memoria local (DB no disponible)")
            
            # Agregar a la lista local para la UI
            new_activity = Activity(**new_activity_data)
            self.activities.append(new_activity)
            self._update_gantt_data()
            
        except Exception as e:
            print(f"❌ Error agregando actividad: {e}")
            # En caso de error, al menos agregarlo localmente
            new_activity = Activity(
                id=len(self.activities) + 1,
                fecha=form_data.get("fecha") or datetime.date.today().isoformat(),
                hora=form_data.get("hora", ""),
                hora_fin=form_data.get("hora_fin", ""),
                planificadas=form_data.get("planificadas", ""),
                realizadas=form_data.get("realizadas", "") or "N/A",
                resultados=form_data.get("resultados", ""),
                observaciones=form_data.get("observaciones", "")
            )
            self.activities.append(new_activity)
            self._update_gantt_data()

    def delete_activity(self, activity: Activity):
        """Elimina una actividad de la base de datos y actualiza el gráfico."""
        try:
            if self.db_connected and activity.id > 0:
                # Eliminar de la base de datos
                db = get_db()
                db_activity = db.query(ActivityDB).filter(ActivityDB.id == activity.id).first()
                if db_activity:
                    db.delete(db_activity)
                    db.commit()
                    print(f"✅ Actividad {activity.id} eliminada de PostgreSQL")
                db.close()
            else:
                print("⚠️  Eliminando solo de memoria local (DB no disponible)")
            
            # Eliminar de la lista local
            if activity in self.activities:
                self.activities.remove(activity)
                self._update_gantt_data()
                
        except Exception as e:
            print(f"❌ Error eliminando actividad: {e}")
            # Fallback: eliminar solo localmente
            if activity in self.activities:
                self.activities.remove(activity)
                self._update_gantt_data()

    def export_to_pdf(self):
        """Genera y descarga un PDF completo con tabla y gráfico Gantt usando ReportLab y matplotlib."""
        try:
            # Crear buffer para el PDF
            buffer = io.BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=0.5*inch)
            
            # Estilos
            styles = getSampleStyleSheet()
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=18,
                spaceAfter=30,
                alignment=1,  # Centrado
                textColor=colors.darkblue
            )
            
            # Contenido del PDF
            story = []
            
            # Título (sin emoji para evitar problemas de encoding)
            title = Paragraph("CRONOGRAMA DE ACTIVIDADES", title_style)
            story.append(title)
            
            # Fecha
            today = datetime.date.today().strftime("%d/%m/%Y")
            date_para = Paragraph(f"<para align=center>Fecha del reporte: {today}</para>", styles['Normal'])
            story.append(date_para)
            story.append(Spacer(1, 20))
            
            # Tabla de actividades
            if self.activities:
                # Título de la sección
                section_title = Paragraph("REGISTRO DE ACTIVIDADES", styles['Heading2'])
                story.append(section_title)
                story.append(Spacer(1, 12))
                
                # Preparar datos de la tabla con mejor ajuste de texto
                table_data = [
                    ['Fecha', 'Hora Inicio', 'Hora Fin', 'Actividades Planificadas', 'Realizadas', 'Resultados', 'Observaciones']
                ]
                
                for activity in self.activities:
                    # Crear estilo personalizado para celdas con ajuste automático
                    cell_style = ParagraphStyle(
                        'CellStyle',
                        parent=styles['Normal'],
                        fontSize=7,
                        leading=8,
                        wordWrap='LTR',
                        alignment=0  # Alineación izquierda
                    )
                    
                    # Usar Paragraph para permitir ajuste de texto en lugar de truncar
                    planificadas_para = Paragraph(activity.planificadas or '', cell_style)
                    realizadas_para = Paragraph(activity.realizadas or '', cell_style)
                    resultados_para = Paragraph(activity.resultados or '', cell_style)
                    observaciones_para = Paragraph(activity.observaciones or '', cell_style)
                    
                    table_data.append([
                        activity.fecha,
                        activity.hora,
                        activity.hora_fin,
                        planificadas_para,
                        realizadas_para,
                        resultados_para,
                        observaciones_para
                    ])
                
                # Crear tabla con anchos automáticos (None permite autoajuste)
                # Mantener anchos relativos para las 7 columnas
                page_width = 7.5*inch  # Ancho disponible en página A4 con márgenes
                table = Table(table_data, colWidths=[
                    page_width * 0.08,   # Fecha (8%)
                    page_width * 0.08,   # Hora Inicio (8%)
                    page_width * 0.08,   # Hora Fin (8%)
                    page_width * 0.32,   # Actividades Planificadas (32%)
                    page_width * 0.16,   # Realizadas (16%)
                    page_width * 0.14,   # Resultados (14%)
                    page_width * 0.14    # Observaciones (14%)
                ])
                
                # Estilo de la tabla con autoajuste y wrap de texto
                table.setStyle(TableStyle([
                    # Header
                    ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 8),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
                    ('TOPPADDING', (0, 0), (-1, 0), 4),
                    
                    # Datos
                    ('BACKGROUND', (0, 1), (-1, -1), colors.lightgrey),
                    ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                    ('FONTSIZE', (0, 1), (-1, -1), 7),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
                    
                    # Bordes
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                    ('LEFTPADDING', (0, 0), (-1, -1), 4),
                    ('RIGHTPADDING', (0, 0), (-1, -1), 4),
                    ('TOPPADDING', (0, 1), (-1, -1), 6),
                    ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
                    
                    # Ajuste automático de altura de fila
                    ('WORDWRAP', (0, 0), (-1, -1), True),
                ]))
                
                story.append(table)
                story.append(Spacer(1, 30))
                
                # Gráfico de Gantt con matplotlib (versión simplificada)
                if len(self.gantt_data) > 0:
                    gantt_title = Paragraph("DIAGRAMA DE GANTT", styles['Heading2'])
                    story.append(gantt_title)
                    story.append(Spacer(1, 12))
                    
                    try:
                        # Crear gráfico con matplotlib
                        fig, ax = plt.subplots(figsize=(10, 6))
                        
                        # Colores para las barras
                        colors_list = ['#636efa', '#EF553B', '#00cc96', '#ab63fa', '#FFA15A', '#19d3f3', '#FF6692', '#B6E880']
                        
                        # Dibujar barras del Gantt
                        for i, item in enumerate(self.gantt_data):
                            color = colors_list[i % len(colors_list)]
                            ax.barh(i, item['duracion'], left=item['inicio'], height=0.6, 
                                   color=color, alpha=0.8)
                            
                            # Etiqueta en la barra
                            ax.text(item['inicio'] + item['duracion']/2, i, 
                                   f"{item['hora_texto']}", 
                                   ha='center', va='center', fontsize=8, fontweight='bold')
                        
                        # Configurar el gráfico
                        ax.set_xlabel('Hora del día', fontsize=12, fontweight='bold')
                        ax.set_ylabel('Actividades', fontsize=12, fontweight='bold')
                        ax.set_title('Cronograma de Actividades Diarias', fontsize=14, fontweight='bold')
                        
                        # Configurar eje Y
                        activity_labels = [f"Act. {i+1}: {item['actividad']}" for i, item in enumerate(self.gantt_data)]
                        ax.set_yticks(range(len(self.gantt_data)))
                        ax.set_yticklabels(activity_labels)
                        ax.invert_yaxis()
                        
                        # Configurar eje X (horas)
                        ax.set_xlim(7, 20)
                        ax.set_xticks(range(8, 20))
                        ax.set_xticklabels([f"{h}:00" for h in range(8, 20)])
                        ax.grid(True, axis='x', alpha=0.3)
                        
                        plt.tight_layout()
                        
                        # Guardar en buffer de bytes persistente
                        img_data = io.BytesIO()
                        fig.savefig(img_data, format='PNG', dpi=200, bbox_inches='tight')
                        plt.close(fig)  # Cerrar figura inmediatamente
                        
                        # Resetear posición del buffer
                        img_data.seek(0)
                        
                        # Leer todos los datos antes de crear la imagen
                        image_bytes = img_data.read()
                        img_data.close()
                        
                        # Crear nuevo buffer con los datos
                        final_buffer = io.BytesIO(image_bytes)
                        
                        # Agregar imagen al PDF
                        img = Image(final_buffer, width=7*inch, height=4*inch)
                        story.append(img)
                        
                        print("Gráfico agregado exitosamente al PDF")
                        
                    except Exception as chart_error:
                        print(f"Error creando gráfico: {chart_error}")
                        import traceback
                        traceback.print_exc()
                        # Continuar sin gráfico si hay error
                        error_msg = Paragraph("(Error generando gráfico de Gantt)", styles['Normal'])
                        story.append(error_msg)
            
            else:
                # Sin actividades
                no_data = Paragraph("No hay actividades registradas para generar el reporte.", styles['Normal'])
                story.append(no_data)
            
            # Pie de página removido para informe formal
            
            # Generar PDF
            doc.build(story)
            
            # Preparar descarga
            buffer.seek(0)
            pdf_data = buffer.getvalue()
            
            filename = f"Cronograma_Actividades_{today.replace('/', '-')}.pdf"
            
            # Cerrar buffer después de obtener los datos
            buffer.close()
            
            return rx.download(
                data=pdf_data,
                filename=filename
            )
            
        except Exception as e:
            print(f"Error generando PDF: {e}")
            import traceback
            traceback.print_exc()
            # En caso de error, mostrar mensaje al usuario
            return rx.window_alert(f"Error generando PDF: {str(e)}")


def index() -> rx.Component:
    """La interfaz principal de la aplicación."""
    return rx.fragment(
        add_pdf_scripts(),
        rx.container(
        rx.vstack(
            # --- Encabezado con Título y Botón ---
            rx.hstack(
                rx.heading("Cronograma de Actividades", size="8"),
                rx.spacer(),
                rx.button(
                    "📄 Exportar Reporte PDF",
                    on_click=State.export_to_pdf,
                    size="3",
                    color_scheme="blue",
                    variant="solid",
                    loading=False
                ),
                align="center",
                width="100%",
                margin_bottom="1em",
            ),
            
            # --- Diagrama de Gantt con Plotly (Idéntico al ejemplo HTML) ---
            rx.cond(
                State.has_activities,
                rx.box(
                    rx.heading("📊 Cronograma de Actividades - Diagrama de Gantt", size="7", margin_bottom="1em", text_align="center"),
                    rx.plotly(
                        data=State.plotly_gantt_figure,
                        id="gantt-chart-container",
                        style={"width": "100%", "height": "700px", "min-height": "600px", "min-width": "1200px"}
                    ),
                    margin_bottom="2em"
                ),
                # Sin actividades
                rx.center(
                    rx.vstack(
                        rx.icon(tag="calendar", size=32, color_scheme="blue"),
                        rx.heading("Sin actividades registradas", size="5"),
                        rx.text("Agrega actividades usando el formulario de abajo para ver el diagrama de Gantt.", 
                               text_align="center", color_scheme="gray"),
                        spacing="3",
                        align="center"
                    ),
                    width="100%",
                    height="20em",
                    bg="#f9f9f9",
                    border="1px solid #eee",
                    border_radius="md",
                    padding="2em",
                    margin_bottom="2em"
                )
            ),
            
            # --- Formulario ---
            rx.card(
                rx.vstack(
                    rx.heading("Nueva Actividad", size="6", margin_bottom="0.5em"),
                    rx.form(
                        rx.vstack(
                            rx.hstack(
                                rx.input(
                                    placeholder="Fecha", 
                                    name="fecha", 
                                    type="date", 
                                    width="100%", 
                                    default_value=State.get_today_date, 
                                    required=True
                                ),
                                rx.input(placeholder="Hora Inicio", name="hora", type="time", width="100%", required=True),
                                rx.input(placeholder="Hora Fin", name="hora_fin", type="time", width="100%", required=True),
                                spacing="4",
                                width="100%",
                                direction={"base": "column", "md": "row"},
                            ),
                            rx.text_area(placeholder="Actividades Planificadas", name="planificadas", width="100%", required=True),
                            rx.text_area(placeholder="Actividades Realizadas (Opcional)", name="realizadas", width="100%"),
                            rx.text_area(placeholder="Resultados / Avances", name="resultados", width="100%"),
                            rx.text_area(placeholder="Observaciones / Dificultades", name="observaciones", width="100%"),
                            rx.button("Agregar Actividad", type="submit", width="100%"),
                            spacing="4",
                        ),
                        on_submit=State.add_activity,
                        width="100%",
                    ),
                    spacing="4",
                    width="100%",
                ),
                width="100%",
                margin_bottom="2em",
            ),

            # --- Tabla de Actividades ---
            rx.heading("Registro de Actividades", size="6", margin_bottom="0.5em"),
            rx.table.root(
                rx.table.header(
                    rx.table.row(
                        rx.table.column_header_cell("Fecha"),
                        rx.table.column_header_cell("Hora Inicio"),
                        rx.table.column_header_cell("Hora Fin"),
                        rx.table.column_header_cell("Planificadas"),
                        rx.table.column_header_cell("Realizadas"),
                        rx.table.column_header_cell("Resultados"),
                        rx.table.column_header_cell("Observaciones"),
                        rx.table.column_header_cell("Acciones"),
                    )
                ),
                rx.table.body(
                    rx.foreach(
                        State.activities,
                        lambda activity: rx.table.row(
                            rx.table.cell(activity.fecha),
                            rx.table.cell(activity.hora),
                            rx.table.cell(activity.hora_fin),
                            rx.table.cell(activity.planificadas),
                            rx.table.cell(activity.realizadas),
                            rx.table.cell(activity.resultados),
                            rx.table.cell(activity.observaciones),
                            rx.table.cell(
                                rx.button("Eliminar", on_click=State.delete_activity(activity), color_scheme="red", variant="soft")
                            ),
                        ),
                    )
                ),
                variant="surface",
                width="100%",
            ),
            spacing="6",
            width="100%",
            align="center",
        ),
        padding_top="2em",
        max_width="1800px",  # Mucho más ancho para el diagrama
        margin="auto",
        )
    )

def add_pdf_scripts() -> rx.Component:
    """Scripts ya no necesarios - ahora usamos Python/ReportLab."""
    return rx.fragment()

# Configuración y ejecución de la app
app = rx.App()
app.add_page(index, route="/", title="Cronograma de Actividades")