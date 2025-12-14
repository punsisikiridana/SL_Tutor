"""
Experiment Tracker
=================

MLflow-based experiment tracking for systematic evaluation of different RAG configurations.
Tracks all experiments, parameters, metrics, and artifacts for reproducibility.
"""

import mlflow
import mlflow.sklearn
from mlflow.tracking import MlflowClient
from pathlib import Path
import json
import pandas as pd
from typing import Dict, Any, List, Optional
from datetime import datetime
import logging
from dataclasses import dataclass, asdict
import os

@dataclass
class ExperimentConfig:
    """Configuration for a single experiment"""
    experiment_name: str
    run_name: str
    embedding_model: str
    retrieval_strategy: str  # 'semantic', 'bm25', 'hybrid'
    chunk_size: int
    chunk_overlap: int
    llm_model: str
    llm_temperature: float
    llm_max_tokens: int
    reranker: Optional[str] = None
    translation_method: Optional[str] = None  # For Sinhala experiments
    prompt_template: str = "default"
    additional_params: Dict[str, Any] = None

@dataclass
class ExperimentResult:
    """Results from a single experiment"""
    run_id: str
    config: ExperimentConfig
    metrics: Dict[str, float]
    query_results: List[Dict[str, Any]]
    total_cost: float
    total_time: float
    timestamp: str

class ExperimentTracker:
    """
    Centralized experiment tracking using MLflow.
    
    Features:
    - Automatic parameter logging
    - Metric tracking across runs
    - Artifact management (configs, results, models)
    - Experiment comparison and analysis
    - Cost tracking
    """
    
    def __init__(self, tracking_uri: Optional[str] = None, experiment_name: str = "SL_Tutor_Research"):
        """
        Initialize experiment tracker.
        
        Args:
            tracking_uri: MLflow tracking URI (defaults to local ./mlruns)
            experiment_name: Name of the MLflow experiment
        """
        self.logger = logging.getLogger("ExperimentTracker")
        
        # Set up MLflow tracking
        if tracking_uri is None:
            # Use local directory
            tracking_dir = Path(__file__).parent.parent / "mlruns"
            tracking_dir.mkdir(exist_ok=True)
            tracking_uri = f"file://{tracking_dir.absolute()}"
        
        mlflow.set_tracking_uri(tracking_uri)
        
        # Create or get experiment
        self.experiment_name = experiment_name
        try:
            self.experiment_id = mlflow.create_experiment(
                experiment_name,
                artifact_location=str(Path(__file__).parent / "results")
            )
        except mlflow.exceptions.MlflowException:
            # Experiment already exists
            self.experiment_id = mlflow.get_experiment_by_name(experiment_name).experiment_id
        
        mlflow.set_experiment(experiment_name)
        
        self.client = MlflowClient()
        self.current_run = None
        
        self.logger.info(f"Experiment tracker initialized: {experiment_name}")
        self.logger.info(f"Tracking URI: {tracking_uri}")
    
    def start_run(self, config: ExperimentConfig) -> str:
        """
        Start a new experiment run.
        
        Args:
            config: Experiment configuration
            
        Returns:
            Run ID
        """
        # Create run name with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        run_name = f"{config.run_name}_{timestamp}"
        
        # Start MLflow run
        self.current_run = mlflow.start_run(run_name=run_name)
        run_id = self.current_run.info.run_id
        
        # Log all configuration parameters
        params = asdict(config)
        if params.get('additional_params'):
            additional = params.pop('additional_params')
            params.update(additional)
        
        for key, value in params.items():
            if value is not None:
                mlflow.log_param(key, value)
        
        # Log configuration as artifact
        config_path = Path(mlflow.get_artifact_uri()) / "config.json"
        config_path.parent.mkdir(parents=True, exist_ok=True)
        
        self.logger.info(f"Started experiment run: {run_name} (ID: {run_id})")
        
        return run_id
    
    def log_metric(self, key: str, value: float, step: Optional[int] = None):
        """Log a single metric"""
        mlflow.log_metric(key, value, step=step)
    
    def log_metrics(self, metrics: Dict[str, float], step: Optional[int] = None):
        """Log multiple metrics"""
        for key, value in metrics.items():
            if isinstance(value, (int, float)):
                mlflow.log_metric(key, value, step=step)
            else:
                self.logger.warning(f"Skipping non-numeric metric: {key} = {value}")
    
    def log_artifact(self, artifact_path: str, artifact_name: Optional[str] = None):
        """Log an artifact (file)"""
        mlflow.log_artifact(artifact_path, artifact_name)
    
    def log_dict(self, dictionary: Dict[str, Any], filename: str):
        """Log a dictionary as JSON artifact"""
        temp_path = Path("/tmp") / filename
        with open(temp_path, 'w') as f:
            json.dump(dictionary, f, indent=2)
        mlflow.log_artifact(str(temp_path))
        temp_path.unlink()
    
    def log_dataframe(self, df: pd.DataFrame, filename: str):
        """Log a pandas DataFrame as CSV artifact"""
        temp_path = Path("/tmp") / filename
        df.to_csv(temp_path, index=False)
        mlflow.log_artifact(str(temp_path))
        temp_path.unlink()
    
    def log_cost(self, total_cost: float, cost_breakdown: Optional[Dict[str, float]] = None):
        """Log experiment cost"""
        mlflow.log_metric("total_cost_usd", total_cost)
        if cost_breakdown:
            for key, value in cost_breakdown.items():
                mlflow.log_metric(f"cost_{key}_usd", value)
    
    def end_run(self, status: str = "FINISHED"):
        """End the current experiment run"""
        if self.current_run:
            mlflow.end_run(status=status)
            self.logger.info(f"Ended run: {self.current_run.info.run_id}")
            self.current_run = None
    
    def get_experiment_results(self, experiment_name: Optional[str] = None) -> pd.DataFrame:
        """
        Get all results from an experiment as DataFrame.
        
        Args:
            experiment_name: Name of experiment (defaults to current)
            
        Returns:
            DataFrame with all runs and their metrics
        """
        exp_name = experiment_name or self.experiment_name
        experiment = mlflow.get_experiment_by_name(exp_name)
        
        if not experiment:
            self.logger.warning(f"Experiment not found: {exp_name}")
            return pd.DataFrame()
        
        runs = mlflow.search_runs(experiment_ids=[experiment.experiment_id])
        return runs
    
    def compare_runs(self, run_ids: List[str]) -> pd.DataFrame:
        """
        Compare multiple runs side by side.
        
        Args:
            run_ids: List of run IDs to compare
            
        Returns:
            Comparison DataFrame
        """
        runs_data = []
        
        for run_id in run_ids:
            run = self.client.get_run(run_id)
            run_data = {
                'run_id': run_id,
                'run_name': run.data.tags.get('mlflow.runName', 'Unknown'),
                **run.data.params,
                **run.data.metrics
            }
            runs_data.append(run_data)
        
        return pd.DataFrame(runs_data)
    
    def get_best_run(self, metric: str, mode: str = 'max') -> Optional[mlflow.entities.Run]:
        """
        Get the best run based on a metric.
        
        Args:
            metric: Metric name to optimize
            mode: 'max' or 'min'
            
        Returns:
            Best run object
        """
        runs = mlflow.search_runs(
            experiment_ids=[self.experiment_id],
            order_by=[f"metrics.{metric} {'DESC' if mode == 'max' else 'ASC'}"],
            max_results=1
        )
        
        if len(runs) == 0:
            return None
        
        run_id = runs.iloc[0]['run_id']
        return self.client.get_run(run_id)
    
    def export_results(self, output_path: str, format: str = 'csv'):
        """
        Export all experiment results.
        
        Args:
            output_path: Path to save results
            format: 'csv', 'json', or 'excel'
        """
        results = self.get_experiment_results()
        
        if format == 'csv':
            results.to_csv(output_path, index=False)
        elif format == 'json':
            results.to_json(output_path, orient='records', indent=2)
        elif format == 'excel':
            results.to_excel(output_path, index=False)
        else:
            raise ValueError(f"Unsupported format: {format}")
        
        self.logger.info(f"Exported {len(results)} runs to {output_path}")
    
    def create_comparison_report(self, metric_groups: Optional[Dict[str, List[str]]] = None) -> str:
        """
        Create a comprehensive comparison report.
        
        Args:
            metric_groups: Dictionary of metric groups for organized reporting
            
        Returns:
            Markdown formatted report
        """
        results = self.get_experiment_results()
        
        if len(results) == 0:
            return "No experiments found."
        
        report_lines = [
            "# Experiment Comparison Report",
            f"\n**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"\n**Total Runs:** {len(results)}",
            "\n---\n"
        ]
        
        # Default metric groups
        if metric_groups is None:
            metric_groups = {
                "Retrieval Metrics": ["precision_at_1", "precision_at_3", "recall_at_3", "mrr"],
                "Generation Metrics": ["bleu_score", "rouge_l", "bertscore_f1"],
                "Performance": ["avg_latency_ms", "total_cost_usd"]
            }
        
        # Summary statistics for each metric group
        for group_name, metrics in metric_groups.items():
            report_lines.append(f"\n## {group_name}\n")
            
            for metric in metrics:
                if f"metrics.{metric}" in results.columns:
                    metric_col = results[f"metrics.{metric}"]
                    report_lines.append(f"### {metric}")
                    report_lines.append(f"- **Best:** {metric_col.max():.4f}")
                    report_lines.append(f"- **Mean:** {metric_col.mean():.4f}")
                    report_lines.append(f"- **Std:** {metric_col.std():.4f}\n")
        
        # Top 5 runs
        report_lines.append("\n## Top 5 Runs (by MRR)\n")
        if "metrics.mrr" in results.columns:
            top_runs = results.nlargest(5, "metrics.mrr")
            for idx, row in top_runs.iterrows():
                run_name = row.get('tags.mlflow.runName', 'Unknown')
                mrr = row.get('metrics.mrr', 0)
                report_lines.append(f"{idx+1}. **{run_name}** - MRR: {mrr:.4f}")
        
        return "\n".join(report_lines)


class WandbTracker:
    """
    Alternative tracker using Weights & Biases.
    Can be used alongside MLflow for richer visualizations.
    """
    
    def __init__(self, project_name: str = "sl-tutor-research", entity: Optional[str] = None):
        """
        Initialize WandB tracker.
        
        Args:
            project_name: WandB project name
            entity: WandB entity (username or team)
        """
        try:
            import wandb
            self.wandb = wandb
            self.project_name = project_name
            self.entity = entity
            self.enabled = True
            self.current_run = None
            logging.getLogger("ExperimentTracker").info("WandB tracker initialized")
        except ImportError:
            logging.getLogger("ExperimentTracker").warning("WandB not installed, tracking disabled")
            self.enabled = False
    
    def start_run(self, config: Dict[str, Any], run_name: Optional[str] = None):
        """Start a WandB run"""
        if not self.enabled:
            return
        
        self.current_run = self.wandb.init(
            project=self.project_name,
            entity=self.entity,
            name=run_name,
            config=config,
            reinit=True
        )
    
    def log_metrics(self, metrics: Dict[str, float], step: Optional[int] = None):
        """Log metrics to WandB"""
        if not self.enabled or not self.current_run:
            return
        
        self.wandb.log(metrics, step=step)
    
    def log_table(self, table_name: str, data: pd.DataFrame):
        """Log a table to WandB"""
        if not self.enabled or not self.current_run:
            return
        
        table = self.wandb.Table(dataframe=data)
        self.wandb.log({table_name: table})
    
    def finish_run(self):
        """Finish the current WandB run"""
        if not self.enabled or not self.current_run:
            return
        
        self.current_run.finish()
        self.current_run = None


class ExperimentManager:
    """
    High-level manager for running and comparing experiments.
    Combines MLflow and optionally WandB for comprehensive tracking.
    """
    
    def __init__(self, use_wandb: bool = False):
        """
        Initialize experiment manager.
        
        Args:
            use_wandb: Whether to use WandB in addition to MLflow
        """
        self.mlflow_tracker = ExperimentTracker()
        self.wandb_tracker = WandbTracker() if use_wandb else None
        self.logger = logging.getLogger("ExperimentManager")
        
        # Results storage
        self.results_dir = Path(__file__).parent / "results"
        self.results_dir.mkdir(exist_ok=True)
        
        self.all_results: List[ExperimentResult] = []
    
    def run_experiment(self, config: ExperimentConfig, 
                       evaluation_fn, 
                       test_queries: List[str]) -> ExperimentResult:
        """
        Run a complete experiment with the given configuration.
        
        Args:
            config: Experiment configuration
            evaluation_fn: Function that takes (config, queries) and returns metrics
            test_queries: List of test queries to evaluate
            
        Returns:
            ExperimentResult with all metrics and metadata
        """
        self.logger.info(f"Starting experiment: {config.run_name}")
        
        # Start tracking
        run_id = self.mlflow_tracker.start_run(config)
        if self.wandb_tracker:
            self.wandb_tracker.start_run(asdict(config), config.run_name)
        
        start_time = datetime.now()
        
        try:
            # Run evaluation
            metrics, query_results, cost = evaluation_fn(config, test_queries)
            
            # Calculate total time
            total_time = (datetime.now() - start_time).total_seconds()
            
            # Log metrics
            self.mlflow_tracker.log_metrics(metrics)
            self.mlflow_tracker.log_cost(cost)
            self.mlflow_tracker.log_metric("total_time_seconds", total_time)
            
            if self.wandb_tracker:
                self.wandb_tracker.log_metrics({**metrics, "total_cost_usd": cost})
            
            # Log query results as artifact
            results_data = {
                "config": asdict(config),
                "metrics": metrics,
                "query_results": query_results,
                "cost": cost,
                "time": total_time
            }
            self.mlflow_tracker.log_dict(results_data, "results.json")
            
            # Create result object
            result = ExperimentResult(
                run_id=run_id,
                config=config,
                metrics=metrics,
                query_results=query_results,
                total_cost=cost,
                total_time=total_time,
                timestamp=start_time.isoformat()
            )
            
            self.all_results.append(result)
            
            # Save to file
            self._save_result(result)
            
            self.logger.info(f"Experiment completed: {config.run_name}")
            self.logger.info(f"Key metrics: {metrics}")
            
            return result
            
        except Exception as e:
            self.logger.error(f"Experiment failed: {e}")
            self.mlflow_tracker.end_run(status="FAILED")
            if self.wandb_tracker:
                self.wandb_tracker.finish_run()
            raise
        
        finally:
            # End tracking
            self.mlflow_tracker.end_run(status="FINISHED")
            if self.wandb_tracker:
                self.wandb_tracker.finish_run()
    
    def _save_result(self, result: ExperimentResult):
        """Save result to JSON file"""
        timestamp = datetime.fromisoformat(result.timestamp).strftime("%Y%m%d_%H%M%S")
        filename = f"{result.config.run_name}_{timestamp}.json"
        filepath = self.results_dir / filename
        
        with open(filepath, 'w') as f:
            json.dump({
                "run_id": result.run_id,
                "config": asdict(result.config),
                "metrics": result.metrics,
                "query_results": result.query_results,
                "total_cost": result.total_cost,
                "total_time": result.total_time,
                "timestamp": result.timestamp
            }, f, indent=2)
    
    def load_all_results(self) -> List[ExperimentResult]:
        """Load all saved experiment results"""
        results = []
        
        for filepath in self.results_dir.glob("*.json"):
            try:
                with open(filepath, 'r') as f:
                    data = json.load(f)
                
                result = ExperimentResult(
                    run_id=data["run_id"],
                    config=ExperimentConfig(**data["config"]),
                    metrics=data["metrics"],
                    query_results=data["query_results"],
                    total_cost=data["total_cost"],
                    total_time=data["total_time"],
                    timestamp=data["timestamp"]
                )
                results.append(result)
            except Exception as e:
                self.logger.warning(f"Failed to load result from {filepath}: {e}")
        
        return results
    
    def create_comparison_table(self, metric_names: List[str]) -> pd.DataFrame:
        """
        Create comparison table for specified metrics across all experiments.
        
        Args:
            metric_names: List of metric names to include
            
        Returns:
            DataFrame with comparison data
        """
        if not self.all_results:
            self.all_results = self.load_all_results()
        
        comparison_data = []
        
        for result in self.all_results:
            row = {
                "Run Name": result.config.run_name,
                "Embedding": result.config.embedding_model,
                "Retrieval": result.config.retrieval_strategy,
                "LLM": result.config.llm_model,
                "Chunk Size": result.config.chunk_size,
            }
            
            for metric_name in metric_names:
                row[metric_name] = result.metrics.get(metric_name, None)
            
            row["Cost ($)"] = result.total_cost
            row["Time (s)"] = result.total_time
            
            comparison_data.append(row)
        
        return pd.DataFrame(comparison_data)
    
    def generate_latex_table(self, metric_names: List[str], output_path: Optional[str] = None) -> str:
        """
        Generate LaTeX table for thesis.
        
        Args:
            metric_names: Metrics to include in table
            output_path: Optional path to save LaTeX file
            
        Returns:
            LaTeX table string
        """
        df = self.create_comparison_table(metric_names)
        latex = df.to_latex(index=False, float_format="%.4f")
        
        if output_path:
            with open(output_path, 'w') as f:
                f.write(latex)
        
        return latex
    
    def plot_metric_comparison(self, metric_name: str, group_by: str = 'embedding_model') -> None:
        """
        Create visualization comparing metric across configurations.
        
        Args:
            metric_name: Metric to visualize
            group_by: Parameter to group by
        """
        try:
            import matplotlib.pyplot as plt
            import seaborn as sns
        except ImportError:
            self.logger.warning("Matplotlib/Seaborn not installed, skipping visualization")
            return
        
        df = self.mlflow_tracker.get_experiment_results()
        
        if f"metrics.{metric_name}" not in df.columns:
            self.logger.warning(f"Metric {metric_name} not found in results")
            return
        
        plt.figure(figsize=(12, 6))
        
        # Group by parameter
        if f"params.{group_by}" in df.columns:
            grouped = df.groupby(f"params.{group_by}")[f"metrics.{metric_name}"].mean()
            grouped.plot(kind='bar')
            plt.title(f"{metric_name} by {group_by}")
            plt.ylabel(metric_name)
            plt.xlabel(group_by)
            plt.xticks(rotation=45, ha='right')
            plt.tight_layout()
            
            # Save plot
            plot_path = self.results_dir / f"{metric_name}_by_{group_by}.png"
            plt.savefig(plot_path, dpi=300, bbox_inches='tight')
            self.logger.info(f"Saved plot to {plot_path}")
            
            plt.close()

