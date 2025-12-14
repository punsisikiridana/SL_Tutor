"""
Compare Results Utility
=======================

Utility to compare multiple baseline/experiment CSV results side-by-side.
"""

import pandas as pd
from pathlib import Path
from typing import List
import sys

def load_and_compare_csvs(csv_files: List[Path], output_file: str = None):
    """
    Load multiple CSV files and create a comparison report.
    
    Args:
        csv_files: List of CSV file paths
        output_file: Optional output file for comparison CSV
    """
    
    if not csv_files:
        print("❌ No CSV files provided")
        return
    
    print(f"\n📊 Comparing {len(csv_files)} result files...")
    print("=" * 70)
    
    dataframes = []
    labels = []
    
    for i, csv_file in enumerate(csv_files, 1):
        try:
            df = pd.read_csv(csv_file)
            # Filter out summary rows
            df = df[df['question_id'] != 'SUMMARY METRICS'].copy()
            df = df[~df['question_id'].isna()].copy()
            
            dataframes.append(df)
            labels.append(f"Run_{i}_{csv_file.stem}")
            
            print(f"\n✅ Loaded: {csv_file.name}")
            print(f"   Questions: {len(df)}")
            print(f"   Success rate: {df['success'].sum()}/{len(df)} ({df['success'].mean()*100:.1f}%)")
            
        except Exception as e:
            print(f"\n❌ Error loading {csv_file.name}: {e}")
    
    if not dataframes:
        print("\n❌ No valid CSV files loaded")
        return
    
    # Create comparison summary
    print("\n" + "=" * 70)
    print("COMPARISON SUMMARY")
    print("=" * 70)
    
    comparison_data = []
    for label, df in zip(labels, dataframes):
        summary = {
            'Run': label,
            'Total Questions': len(df),
            'Successful': df['success'].sum(),
            'Failed': len(df) - df['success'].sum(),
            'Success Rate %': f"{df['success'].mean() * 100:.2f}",
            'Avg Retrieval Time (ms)': f"{df['retrieval_time_ms'].astype(float).mean():.2f}",
            'Avg Generation Time (ms)': f"{df['generation_time_ms'].astype(float).mean():.2f}",
            'Avg Total Time (ms)': f"{df['total_time_ms'].astype(float).mean():.2f}",
            'Avg Answer Length': f"{df['answer_length'].mean():.1f}",
            'Avg Retrieved Docs': f"{df['retrieved_docs_count'].mean():.1f}"
        }
        comparison_data.append(summary)
    
    comparison_df = pd.DataFrame(comparison_data)
    print("\n" + comparison_df.to_string(index=False))
    
    # Save comparison if output file specified
    if output_file:
        output_path = Path(output_file)
        comparison_df.to_csv(output_path, index=False)
        print(f"\n✅ Comparison saved to: {output_path}")
    
    # Question-by-question comparison
    if len(dataframes) > 1:
        print("\n" + "=" * 70)
        print("QUESTION-BY-QUESTION COMPARISON")
        print("=" * 70)
        
        # Align by question_id
        question_ids = dataframes[0]['question_id'].tolist()
        
        for qid in question_ids[:5]:  # Show first 5 as example
            print(f"\n📝 Question: {qid}")
            for label, df in zip(labels, dataframes):
                row = df[df['question_id'] == qid]
                if not row.empty:
                    success = "✅" if row.iloc[0]['success'] else "❌"
                    time = row.iloc[0]['total_time_ms']
                    ans_len = row.iloc[0]['answer_length']
                    print(f"   {label}: {success} | Time: {time}ms | Answer: {ans_len} chars")
        
        if len(question_ids) > 5:
            print(f"\n   ... and {len(question_ids) - 5} more questions")
    
    print("\n" + "=" * 70)
    print("💡 TIP: Open the CSV files in Excel/Google Sheets for detailed comparison")
    print("=" * 70 + "\n")


def main():
    """Main entry point"""
    
    if len(sys.argv) < 2:
        print("""
Usage: python compare_results.py <csv_file1> [csv_file2] [csv_file3] ...

Example:
  python compare_results.py results/baseline/baseline_english_*.csv
  
  # With output file:
  python compare_results.py results/baseline/*.csv --output comparison.csv
        """)
        return
    
    # Parse arguments
    csv_files = []
    output_file = None
    
    args = sys.argv[1:]
    if '--output' in args:
        output_idx = args.index('--output')
        output_file = args[output_idx + 1]
        args = args[:output_idx]
    
    # Resolve file paths
    for arg in args:
        path = Path(arg)
        if path.is_file():
            csv_files.append(path)
        elif '*' in arg:
            # Handle wildcards
            parent = Path(arg).parent
            pattern = Path(arg).name
            csv_files.extend(parent.glob(pattern))
    
    load_and_compare_csvs(csv_files, output_file)


if __name__ == "__main__":
    main()

