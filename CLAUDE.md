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
- **Database Integration**: PostgreSQL database for persistent storage with fallback to memory

## Development Commands

### Environment Setup
```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment (Windows)
.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure PostgreSQL (optional - works without DB)
# Edit .env file with your PostgreSQL credentials
# Run database initialization
python init_db.py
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
  - `database.py` - PostgreSQL database configuration and models
  - `__init__.py` - Package initialization
- `rxconfig.py` - Reflex configuration with TailwindV4 and Sitemap plugins
- `requirements.txt` - Python dependencies (reflex, sqlalchemy, psycopg2-binary, etc.)
- `.env` - PostgreSQL credentials and configuration (not in git)
- `.env.example` - Template for environment variables
- `init_db.py` - Database initialization script
- `README_DB.md` - Database setup documentation
- `assets/` - Static assets (favicon)
- `.venv/` - Virtual environment
- `.web/` - Generated web assets (created by Reflex)
- `.states/` - State persistence directory

## Key Implementation Details

- **State Updates**: All data modifications go through State methods (`add_activity`, `delete_activity`)
- **Form Handling**: Uses Reflex's form system with `on_submit=State.add_activity`
- **Data Processing**: `_update_gantt_data()` method processes activities for chart visualization
- **Styling**: Uses TailwindV4 plugin for CSS styling
- **Export Feature**: PDF export functionality using ReportLab with matplotlib charts
- **PostgreSQL Integration**: Full CRUD operations with automatic fallback to memory storage

## Database Features (Added September 2025)

- **PostgreSQL Backend**: Complete integration with PostgreSQL for persistent data storage
- **Dual Mode Operation**: Works with or without database connection
- **Automatic Migration**: Database tables created automatically via SQLAlchemy
- **Environment Configuration**: Credentials managed via `.env` files
- **Data Models**: 
  - `ActivityDB` (SQLAlchemy model) for database operations
  - `Activity` (Reflex model) for UI compatibility
- **Connection Management**: Automatic connection testing and graceful fallbacks

## PDF Export Improvements

- **Professional Format**: Removed "Generated with Claude Code" footer for formal reports
- **Complete Data**: All 7 columns included (Fecha, Hora Inicio, Hora Fin, Planificadas, Realizadas, Resultados, Observaciones)
- **Auto-adjusting Columns**: Proportional column widths with text wrapping
- **Production Ready**: Works in both development (`reflex run`) and production (`reflex run --env prod`) modes
- **Enhanced Styling**: Better text formatting and cell padding

## Technical Fixes Applied

- **matplotlib Configuration**: Proper backend setup for production environments
- **Dependency Management**: Resolved version conflicts between Reflex and Alembic
- **Database Schema**: Optimized PostgreSQL table structure with indexes
- **Error Handling**: Comprehensive try-catch blocks for database operations

## Known Issues (Resolved)

- ✅ **Data Persistence**: Fixed - Now uses PostgreSQL with memory fallback
- ✅ **PDF Generation in Production**: Fixed - Proper matplotlib backend configuration
- ✅ **PDF Column Issues**: Fixed - All columns visible with proper text wrapping
- ✅ **Dependency Conflicts**: Fixed - Compatible package versions
- ⚠️ **Gantt Chart**: Still disabled due to library compatibility issues (chart available in PDF export)