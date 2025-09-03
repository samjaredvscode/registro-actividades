# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Reflex web application for managing activity schedules ("Cronograma de Actividades"). It's a single-page application that allows users to:

- Create and track planned vs. actual activities
- View activities in a table format
- Visualize time blocks with a Gantt chart (currently disabled due to library issues)
- Export data to PDF

## Core Architecture

The application follows Reflex's reactive architecture:

- **State Management**: Single `State` class in `cronograma_actividades/cronograma_actividades.py` manages all application data
- **Data Model**: `Activity` class defines the structure for activity records (fecha, hora, hora_fin, planificadas, realizadas, resultados, observaciones)
- **UI Components**: Single-page interface using Reflex components (forms, tables, cards)
- **No Database**: Activities are stored in memory in the `State.activities` list

## Development Commands

### Environment Setup
```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment (Windows)
.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Running the Application
```bash
# Run development server
reflex run

# Compile the app
reflex compile

# Initialize new Reflex app (for reference)
reflex init
```

### Project Structure
- `cronograma_actividades/` - Main application module
  - `cronograma_actividades.py` - Main application file with State, Activity model, and UI
  - `__init__.py` - Package initialization
- `rxconfig.py` - Reflex configuration with TailwindV4 and Sitemap plugins
- `requirements.txt` - Python dependencies (reflex==0.8.8)
- `assets/` - Static assets (favicon)
- `.venv/` - Virtual environment
- `.web/` - Generated web assets (created by Reflex)
- `.states/` - State persistence directory

## Key Implementation Details

- **State Updates**: All data modifications go through State methods (`add_activity`, `delete_activity`)
- **Form Handling**: Uses Reflex's form system with `on_submit=State.add_activity`
- **Data Processing**: `_update_gantt_data()` method processes activities for chart visualization
- **Styling**: Uses TailwindV4 plugin for CSS styling
- **Export Feature**: PDF export functionality via JavaScript `exportToPDF()` function

## Known Issues

- Gantt chart component is temporarily disabled due to library errors
- No persistent data storage - activities reset on app restart
- Delete button in table requires lambda function workaround for proper event binding