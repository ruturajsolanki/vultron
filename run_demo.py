"""
AI Demand-to-Delivery Operating System - Demo Script
=====================================================
Runs the full pipeline step-by-step with rich console output.
"""
import sys
import time
import json

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.markdown import Markdown
from rich import box

from ai_delivery_os.engines.pipeline import DeliveryPipeline

console = Console()


SAMPLE_DEMANDS = [
    "Build fraud detection AI for banking",
    "Create internal HR chatbot",
    "Automate invoice processing using AI",
    "Customer support chatbot with multilingual support",
]


def run_demo(demand_text: str | None = None):
    """Run the full demo pipeline with formatted output."""
    if demand_text is None:
        demand_text = SAMPLE_DEMANDS[0]

    pipeline = DeliveryPipeline()

    console.print()
    console.print(Panel.fit(
        "[bold cyan]AI Demand-to-Delivery Operating System[/bold cyan]\n"
        "[dim]Intelligent demand analysis, decision-making, and delivery orchestration[/dim]",
        border_style="cyan",
    ))
    console.print()

    # --- INPUT ---
    console.print(Panel(
        f"[bold]{demand_text}[/bold]",
        title="[yellow]INPUT: Raw Demand[/yellow]",
        border_style="yellow",
    ))
    _pause()

    # Run pipeline steps
    steps = pipeline.run_step_by_step(demand_text, simulate_days=5)

    # --- STEP 1: INGESTION ---
    console.print(Panel(
        f"Demand ID: [bold]{steps['ingestion']['demand_id']}[/bold]\n"
        f"Words: {steps['ingestion']['word_count']} | Source: {steps['ingestion']['source']}",
        title="[green]STEP 1: Demand Ingestion[/green]",
        border_style="green",
    ))
    _pause()

    # --- STEP 2: UNDERSTANDING ---
    u = steps["understanding"]
    understanding_table = Table(box=box.SIMPLE)
    understanding_table.add_column("Attribute", style="cyan")
    understanding_table.add_column("Value", style="white")
    understanding_table.add_row("Problem Type", u["problem_type"])
    understanding_table.add_row("Domain", u["domain"])
    understanding_table.add_row("Complexity", u["complexity"])
    understanding_table.add_row("Urgency", u["urgency"])
    understanding_table.add_row("Required Skills", ", ".join(u["required_skills"]))
    understanding_table.add_row("Key Features", ", ".join(u["key_features"]))
    understanding_table.add_row("Estimated Scope", f"{u['estimated_scope_days']} days")
    understanding_table.add_row("Summary", u["summary"])

    console.print(Panel(
        understanding_table,
        title="[green]STEP 2: AI Understanding[/green]",
        border_style="green",
    ))
    _pause()

    # --- STEP 3: REUSE ANALYSIS ---
    reuse = steps["reuse_analysis"]
    reuse_text = f"Best Reuse Score: [bold]{reuse['best_reuse_score']:.1%}[/bold]\n\n"
    for proj in reuse["similar_projects"][:3]:
        reuse_text += f"  • [{proj['similarity']:.0%}] {proj['description']}\n"
        if proj["reuse_components"]:
            reuse_text += f"    Reusable: {', '.join(proj['reuse_components'][:3])}\n"

    console.print(Panel(
        reuse_text,
        title="[green]STEP 3: Reuse Analysis (Vector Store)[/green]",
        border_style="green",
    ))
    _pause()

    # --- STEP 4: DECISION ---
    d = steps["decision"]
    decision_table = Table(box=box.SIMPLE)
    decision_table.add_column("Attribute", style="cyan")
    decision_table.add_column("Value", style="white")
    decision_table.add_row("Execution Mode", f"[bold]{d['execution_mode'].replace('_', ' ').upper()}[/bold]")
    decision_table.add_row("Project Type", d["project_type"].upper())
    decision_table.add_row("Confidence", f"{d['confidence_score']:.0%}")
    decision_table.add_row("Estimated Cost", f"${d['estimated_cost_usd']:,.0f}")
    decision_table.add_row("Estimated Time", f"{d['estimated_time_days']} days")
    decision_table.add_row("Reuse %", f"{d['reuse_percentage']:.0%}")
    decision_table.add_row("Reasoning", d["reasoning"])
    decision_table.add_row("Risks", "; ".join(d["risk_factors"]))

    console.print(Panel(
        decision_table,
        title="[green]STEP 4: Execution Decision (CRITICAL)[/green]",
        border_style="green",
    ))
    _pause()

    # --- STEP 5: ALLOCATION ---
    a = steps["allocation"]
    alloc_table = Table(box=box.ROUNDED)
    alloc_table.add_column("Resource", style="cyan")
    alloc_table.add_column("Type", style="white")
    alloc_table.add_column("Allocation", style="yellow")
    alloc_table.add_column("Cost/Day", style="green")

    for resource in a["team"]:
        emoji = "🤖" if "agent" in resource["resource_type"] else "👤"
        alloc_table.add_row(
            f"{emoji} {resource['name']}",
            resource["resource_type"].replace("_", " "),
            f"{resource['allocation_percentage']:.0%}",
            f"${resource['cost_per_day']}",
        )

    console.print(Panel(
        alloc_table,
        title=f"[green]STEP 5: Resource Allocation (Daily: ${a['total_daily_cost']:,.0f})[/green]",
        border_style="green",
    ))
    _pause()

    # --- STEP 6: EXECUTION ---
    e = steps["execution"]
    exec_text = f"Overall Progress: [bold]{e['overall_progress_pct']:.1f}%[/bold] | Elapsed: {e['elapsed_days']} days\n\n"

    status_emoji = {"completed": "✅", "in_progress": "🔄", "delayed": "⚠️ ", "pending": "⏳"}
    for task in e["tasks"]:
        emoji = status_emoji.get(task["status"], "⏳")
        bar_len = int(task["progress_pct"] / 5)
        bar = "█" * bar_len + "░" * (20 - bar_len)
        exec_text += f"  {emoji} {task['name']:<30} [{bar}] {task['progress_pct']:.0f}%  → {task['assigned_to']}\n"

    if e["is_delayed"]:
        exec_text += f"\n[bold red]⚠️  DELAY: {e['delay_reason']}[/bold red]"

    console.print(Panel(
        exec_text,
        title="[green]STEP 6: Execution Simulation[/green]",
        border_style="green",
    ))
    _pause()

    # --- STEP 7: REBALANCING ---
    r = steps["rebalancing"]
    if r:
        rebal_text = f"[bold red]Trigger: {r['trigger']}[/bold red]\n\n"
        rebal_text += "Actions:\n"
        for action in r["actions"]:
            rebal_text += f"  • [{action['action_type']}] {action['reasoning']}\n"
        rebal_text += f"\n{r['explanation']}"
    else:
        rebal_text = "[bold green]No rebalancing needed - execution on track[/bold green]"

    console.print(Panel(
        rebal_text,
        title="[green]STEP 7: Monitoring & Rebalancing[/green]",
        border_style="green",
    ))
    _pause()

    # --- STEP 8: EXPLANATION ---
    console.print(Panel(
        steps["explanation"],
        title="[bold magenta]STEP 8: Final Explanation (WHY)[/bold magenta]",
        border_style="magenta",
    ))

    console.print()
    console.print("[bold green]✓ Pipeline Complete[/bold green]")
    console.print()

    return steps


def run_all_demos():
    """Run demo for all sample demands."""
    console.print(Panel.fit(
        "[bold]Running all sample demands through the pipeline[/bold]",
        border_style="cyan",
    ))

    for i, demand in enumerate(SAMPLE_DEMANDS, 1):
        console.print(f"\n{'='*80}")
        console.print(f"[bold cyan]DEMO {i}/{len(SAMPLE_DEMANDS)}[/bold cyan]")
        console.print(f"{'='*80}")
        run_demo(demand)
        console.print()


def _pause(seconds: float = 0.3):
    """Brief pause for readability in demo mode."""
    time.sleep(seconds)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        if sys.argv[1] == "--all":
            run_all_demos()
        else:
            run_demo(" ".join(sys.argv[1:]))
    else:
        run_demo()
