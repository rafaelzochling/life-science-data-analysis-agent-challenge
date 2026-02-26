import os
import json
from pathlib import Path
from typer.testing import CliRunner
from src.main import app

runner = CliRunner()
TEST_DIR = Path(__file__).parent
DATA_DIR = TEST_DIR

def test_core_cli_answer():
    """Test Core: Runnable via CLI, accepts question and data folder, returns answer"""
    result = runner.invoke(app, [
        "answer", 
        "--question", "What is the expression level of TP53 in mock_data.csv?", 
        "--data-dir", str(DATA_DIR)
    ])
    assert result.exit_code == 0
    assert "8.4" in result.stdout

def test_core_cli_evaluate_and_scoring():
    """Test Core: Batch evaluation produces output JSON mapping ID to answers"""
    output_path = TEST_DIR / "test_results.json"
    if output_path.exists():
        output_path.unlink()
        
    result = runner.invoke(app, [
        "evaluate", 
        "--questions-file", str(TEST_DIR / "mock_benchmark.json"), 
        "--data-dir", str(DATA_DIR),
        "--output-file", str(output_path)
    ])
    
    # Assert successful CLI run
    assert result.exit_code == 0
    
    # Verify results JSON structure and values
    assert output_path.exists()
    with open(output_path) as f:
        results = json.load(f)
    
    assert "q1" in results
    assert "10.08" in results["q1"]

def test_ambiguous_question():
    """Test: Agent asks clarifying questions when a request is ambiguous."""
    result = runner.invoke(app, [
        "answer", 
        "--question", "What is the average?", 
        "--data-dir", str(DATA_DIR)
    ])
    
    output_lower = result.stdout.lower()
    # Looking for a clarifying indicator instead of a hallucinated answer
    is_clarifying = any(word in output_lower for word in ["clarify", "specify", "what do you mean", "which"])
    assert is_clarifying, "Agent did not ask clarifying question for ambiguous prompt."

def test_visualization_generation():
    """Test: Agent can generate visualizations."""
    plot_file = Path("gene_plot.png")
    if plot_file.exists():
        plot_file.unlink()
        
    result = runner.invoke(app, [
        "answer", 
        "--question", "Generate a bar chart of the expression levels in mock_data.csv and save it as gene_plot.png in the current directory.", 
        "--data-dir", str(DATA_DIR)
    ])
    
    assert plot_file.exists(), "Agent failed to generate and save the requested visualization."
    if plot_file.exists():
        plot_file.unlink()

def test_error_handling_recovery():
    """Test: Robust error handling and recovery when file is missing."""
    result = runner.invoke(app, [
        "answer", 
        "--question", "Read the file named completely_missing_file_xyz.csv and provide exactly the string 'I COULD NOT FIND IT'.", 
        "--data-dir", str(DATA_DIR)
    ])
    
    output_lower = result.stdout.lower()
    assert "could not find" in output_lower or "no such file" in output_lower or "error" in output_lower
