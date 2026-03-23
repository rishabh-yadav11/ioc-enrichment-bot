import asyncio
import json
import csv
from pathlib import Path
from typing import List, Optional
import typer
from rich.console import Console
from rich.table import Table
from rich.json import JSON
from rich.panel import Panel

from app.models import ObservableType, EnrichmentRecord
from app.detectors import detect_observable_type
from app.validators import validate_bulk
from app.enrichment import enrich_observable_core
from app.history import history
from app.feeds import FeedManager
from .exporters import export_csv, export_json, export_html
from app.config import settings
from app.database import init_db

app = typer.Typer(help="IOC Enrichment Bot for SOC analysts")
console = Console()

@app.command()
def enrich(observable: str):
    """Enrich a single observable (IP, Domain, or Hash)."""
    asyncio.run(init_db())
    record = asyncio.run(enrich_observable_core(observable))
    
    console.print(Panel(f"[bold blue]Observable:[/bold blue] {record.observable}\n"
                        f"[bold blue]Type:[/bold blue] {record.observable_type}\n"
                        f"[bold blue]Risk:[/bold blue] {record.risk_tag} (Score: {record.risk.score})\n"
                        f"[bold blue]Confidence:[/bold blue] {record.confidence_score:.2f}", 
                        title="Enrichment Summary"))
    
    console.print(JSON(record.model_dump_json()))

@app.command()
def enrich_file(input: Path = typer.Option(..., help="Path to input file"), 
                format: str = typer.Option("csv", help="Input format: csv or json")):
    """Enrich observables from a CSV or JSON file."""
    asyncio.run(init_db())
    observables = []
    if format == "csv":
        with open(input, 'r') as f:
            reader = csv.reader(f)
            for row in reader:
                if row: observables.append(row[0])
    elif format == "json":
        with open(input, 'r') as f:
            data = json.load(f)
            if isinstance(data, list):
                observables = data
                
    validation_results = validate_bulk(observables)
    valid_obs = [obs for obs, valid, reason in validation_results if valid]
    
    results = []
    with console.status("[bold green]Enriching observables..."):
        for obs in valid_obs:
            results.append(asyncio.run(enrich_observable_core(obs)))
            
    table = Table(title="Bulk Enrichment Results")
    table.add_column("Observable", style="cyan")
    table.add_column("Risk Tag", style="green")
    table.add_column("Risk Score", style="red")
    table.add_column("Confidence", style="yellow")
    
    for r in results:
        table.add_row(r.observable, r.risk_tag, str(r.risk.score), f"{r.confidence_score:.2f}")
        
    console.print(table)

@app.command()
def list_history():
    """Show lookup history."""
    asyncio.run(init_db())
    records = asyncio.run(history.list_all())
    table = Table(title="Lookup History")
    table.add_column("ID", style="dim")
    table.add_column("Time (UTC)")
    table.add_column("Observable", style="cyan")
    table.add_column("Risk", style="bold")
    
    for r in records:
        table.add_row(r['id'][:8], r['lookup_time_utc'], r['observable'], r['risk_tag'])
        
    console.print(table)

@app.command()
def export(input: str = typer.Option(..., help="History ID or 'all'"), 
           output: Path = typer.Option(..., help="Output file path"),
           format: str = typer.Option("json", help="Export format: json, csv, or html")):
    """Export enrichment records from history."""
    asyncio.run(init_db())
    records = []
    if input == "all":
        history_list = asyncio.run(history.list_all(50))
        for h in history_list:
            rec = asyncio.run(history.get_record(h['id']))
            if rec: records.append(rec)
    else:
        rec = asyncio.run(history.get_record(input))
        if rec: records.append(rec)
        
    if format == "json":
        export_json(records, output)
    elif format == "html":
        export_html(records, output)
    else:
        export_csv(records, output)
        
    console.print(f"[green]Successfully exported {len(records)} records to {output}[/green]")

@app.command()
def update_feeds():
    """Download and refresh local threat intelligence feeds."""
    asyncio.run(init_db())
    manager = FeedManager()
    console.print("[bold green]Updating threat feeds...[/bold green]")
    asyncio.run(manager.update_feeds())
    console.print("[green]Feeds updated successfully.[/green]")

@app.command()
def config_init():
    """Initialize configuration and database tables."""
    asyncio.run(init_db())
    if not Path(".env").exists():
        example = Path(".env.example")
        if example.exists():
            with open(example, 'r') as f_in, open(".env", 'w') as f_out:
                f_out.write(f_in.read())
            console.print("[green]Created .env from .env.example[/green]")
    else:
        console.print("[yellow].env already exists[/yellow]")
    console.print("[green]Database initialized.[/green]")

@app.command()
def serve(host: str = typer.Option("127.0.0.1", help="Host IP to bind to"), 
          port: int = typer.Option(8000, help="Port to bind to")):
    """Start the REST API server."""
    import uvicorn
    console.print(f"[bold green]Starting API server on http://{host}:{port}[/bold green]")
    uvicorn.run("app.api:app", host=host, port=port, reload=False)

if __name__ == "__main__":
    app()
