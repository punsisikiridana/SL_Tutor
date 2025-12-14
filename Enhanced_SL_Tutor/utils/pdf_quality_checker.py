"""
PDF Quality Checker
==================

Tool to diagnose PDF quality issues including:
- Encoding problems
- OCR corruption
- Language detection
- Text extraction quality
"""

import os
from pathlib import Path
from typing import Dict, List, Any
import logging
from collections import Counter
import unicodedata

try:
    from langchain_community.document_loaders import PyPDFLoader
except ImportError:
    print("Warning: langchain_community not installed")

logger = logging.getLogger("PDFQualityChecker")


class PDFQualityChecker:
    """Check PDF quality and identify issues"""
    
    def __init__(self):
        self.logger = logging.getLogger("PDFQualityChecker")
    
    def analyze_pdf(self, pdf_path: str) -> Dict[str, Any]:
        """
        Analyze a PDF file for quality issues.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Dictionary with quality metrics and issues
        """
        self.logger.info(f"Analyzing PDF: {pdf_path}")
        
        results = {
            "pdf_path": pdf_path,
            "file_size_mb": os.path.getsize(pdf_path) / (1024 * 1024),
            "pages_analyzed": 0,
            "issues": [],
            "quality_score": 0.0,
            "recommendations": []
        }
        
        try:
            # Load PDF
            loader = PyPDFLoader(pdf_path)
            pages = loader.load()
            
            results["pages_analyzed"] = len(pages)
            
            # Analyze content from first 10 pages
            sample_pages = pages[:min(10, len(pages))]
            
            # Collect statistics
            stats = self._collect_text_statistics(sample_pages)
            results["statistics"] = stats
            
            # Detect issues
            issues = self._detect_issues(stats, sample_pages)
            results["issues"] = issues
            
            # Calculate quality score
            quality_score = self._calculate_quality_score(stats, issues)
            results["quality_score"] = quality_score
            
            # Generate recommendations
            recommendations = self._generate_recommendations(issues, stats)
            results["recommendations"] = recommendations
            
            self.logger.info(f"Quality score: {quality_score:.2f}/100")
            
        except Exception as e:
            self.logger.error(f"Failed to analyze PDF: {e}")
            results["error"] = str(e)
        
        return results
    
    def _collect_text_statistics(self, pages: List[Any]) -> Dict[str, Any]:
        """Collect statistics from pages"""
        
        all_text = " ".join([page.page_content for page in pages])
        
        stats = {
            "total_chars": len(all_text),
            "total_words": len(all_text.split()),
            "avg_chars_per_page": len(all_text) / max(len(pages), 1),
            "languages_detected": self._detect_languages(all_text),
            "encoding_quality": self._check_encoding_quality(all_text),
            "alphabetic_ratio": sum(c.isalpha() for c in all_text) / max(len(all_text), 1),
            "whitespace_ratio": sum(c.isspace() for c in all_text) / max(len(all_text), 1),
            "special_char_ratio": sum(not c.isalnum() and not c.isspace() for c in all_text) / max(len(all_text), 1),
            "unique_chars": len(set(all_text)),
            "has_sinhala": self._has_sinhala_chars(all_text),
            "has_tamil": self._has_tamil_chars(all_text),
            "has_english": self._has_english_chars(all_text)
        }
        
        return stats
    
    def _detect_languages(self, text: str) -> Dict[str, int]:
        """Detect languages present in text"""
        
        languages = {
            "sinhala": 0,
            "tamil": 0,
            "english": 0,
            "other": 0
        }
        
        for char in text:
            if '\u0D80' <= char <= '\u0DFF':  # Sinhala Unicode range
                languages["sinhala"] += 1
            elif '\u0B80' <= char <= '\u0BFF':  # Tamil Unicode range
                languages["tamil"] += 1
            elif char.isascii() and char.isalpha():
                languages["english"] += 1
            elif not char.isspace():
                languages["other"] += 1
        
        return languages
    
    def _has_sinhala_chars(self, text: str) -> bool:
        """Check if text contains Sinhala characters"""
        return any('\u0D80' <= char <= '\u0DFF' for char in text)
    
    def _has_tamil_chars(self, text: str) -> bool:
        """Check if text contains Tamil characters"""
        return any('\u0B80' <= char <= '\u0BFF' for char in text)
    
    def _has_english_chars(self, text: str) -> bool:
        """Check if text contains English characters"""
        return any(char.isascii() and char.isalpha() for char in text)
    
    def _check_encoding_quality(self, text: str) -> float:
        """
        Check encoding quality (0-1).
        High quality means most characters are valid Unicode.
        """
        if not text:
            return 0.0
        
        valid_chars = 0
        for char in text:
            try:
                # Check if character has a valid Unicode name
                unicodedata.name(char)
                valid_chars += 1
            except ValueError:
                # Character doesn't have a valid name (likely corrupted)
                pass
        
        return valid_chars / len(text)
    
    def _detect_issues(self, stats: Dict[str, Any], pages: List[Any]) -> List[Dict[str, str]]:
        """Detect quality issues"""
        
        issues = []
        
        # Check for low alphabetic ratio (encoding issues)
        if stats["alphabetic_ratio"] < 0.5:
            issues.append({
                "severity": "high",
                "type": "encoding",
                "message": f"Low alphabetic ratio ({stats['alphabetic_ratio']:.2%}). Possible encoding/OCR issues."
            })
        
        # Check for mixed languages (unexpected)
        languages = stats["languages_detected"]
        lang_count = sum(1 for count in languages.values() if count > 100)
        if lang_count > 2:
            issues.append({
                "severity": "medium",
                "type": "language",
                "message": f"Multiple languages detected: {languages}. May cause retrieval issues."
            })
        
        # Check if Sinhala expected but not found
        if not stats["has_sinhala"]:
            issues.append({
                "severity": "high",
                "type": "language",
                "message": "No Sinhala characters detected. PDF may be in wrong language or corrupted."
            })
        
        # Check for very short pages (OCR failure)
        short_pages = sum(1 for page in pages if len(page.page_content) < 100)
        if short_pages > len(pages) / 2:
            issues.append({
                "severity": "high",
                "type": "ocr",
                "message": f"{short_pages}/{len(pages)} pages have very little text. OCR may have failed."
            })
        
        # Check encoding quality
        if stats["encoding_quality"] < 0.8:
            issues.append({
                "severity": "high",
                "type": "encoding",
                "message": f"Poor encoding quality ({stats['encoding_quality']:.2%}). Many invalid Unicode characters."
            })
        
        # Check for too many special characters
        if stats["special_char_ratio"] > 0.3:
            issues.append({
                "severity": "medium",
                "type": "encoding",
                "message": f"High special character ratio ({stats['special_char_ratio']:.2%}). May indicate corruption."
            })
        
        return issues
    
    def _calculate_quality_score(self, stats: Dict[str, Any], issues: List[Dict[str, str]]) -> float:
        """Calculate overall quality score (0-100)"""
        
        score = 100.0
        
        # Penalize for issues
        for issue in issues:
            if issue["severity"] == "high":
                score -= 20
            elif issue["severity"] == "medium":
                score -= 10
            else:
                score -= 5
        
        # Bonus for good encoding
        score += stats["encoding_quality"] * 10
        
        # Bonus for good alphabetic ratio
        score += stats["alphabetic_ratio"] * 10
        
        return max(0.0, min(100.0, score))
    
    def _generate_recommendations(self, issues: List[Dict[str, str]], stats: Dict[str, Any]) -> List[str]:
        """Generate recommendations based on issues"""
        
        recommendations = []
        
        # Check for specific issues
        has_encoding_issues = any(issue["type"] == "encoding" for issue in issues)
        has_ocr_issues = any(issue["type"] == "ocr" for issue in issues)
        has_language_issues = any(issue["type"] == "language" for issue in issues)
        
        if has_encoding_issues:
            recommendations.append(
                "🔧 Fix encoding issues: Use a PDF with native Unicode text, not scanned images."
            )
            recommendations.append(
                "🔧 If scanned: Re-OCR with Tesseract using '--lang sin' for Sinhala."
            )
        
        if has_ocr_issues:
            recommendations.append(
                "🔧 OCR failed on many pages. Use better quality scans or digital PDFs."
            )
            recommendations.append(
                "🔧 Try: tesseract input.pdf output -l sin --psm 6"
            )
        
        if not stats["has_sinhala"]:
            recommendations.append(
                "⚠️ No Sinhala detected. Verify you have the correct PDF for Sinhala content."
            )
            recommendations.append(
                "🔧 Consider using the English PDF or obtaining proper Sinhala materials."
            )
        
        if has_language_issues:
            recommendations.append(
                "🔧 Multiple languages detected. Consider separating by language or using multilingual embeddings."
            )
        
        # Always recommend multilingual embeddings
        recommendations.append(
            "✅ Use multilingual embedding model: sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
        )
        
        return recommendations
    
    def generate_report(self, results: Dict[str, Any]) -> str:
        """Generate a human-readable report"""
        
        lines = [
            "=" * 70,
            "PDF QUALITY ANALYSIS REPORT",
            "=" * 70,
            f"\n📄 File: {results['pdf_path']}",
            f"📊 Size: {results['file_size_mb']:.2f} MB",
            f"📖 Pages Analyzed: {results['pages_analyzed']}",
            f"\n🎯 QUALITY SCORE: {results['quality_score']:.1f}/100",
            ""
        ]
        
        # Statistics
        if "statistics" in results:
            stats = results["statistics"]
            lines.extend([
                "\n📈 STATISTICS:",
                f"  • Total characters: {stats['total_chars']:,}",
                f"  • Total words: {stats['total_words']:,}",
                f"  • Avg chars per page: {stats['avg_chars_per_page']:.0f}",
                f"  • Alphabetic ratio: {stats['alphabetic_ratio']:.2%}",
                f"  • Encoding quality: {stats['encoding_quality']:.2%}",
                f"\n  Languages detected:",
            ])
            
            for lang, count in stats['languages_detected'].items():
                if count > 0:
                    lines.append(f"    - {lang.capitalize()}: {count:,} chars")
        
        # Issues
        if results["issues"]:
            lines.append("\n⚠️  ISSUES FOUND:")
            for issue in results["issues"]:
                emoji = "🔴" if issue["severity"] == "high" else "🟡" if issue["severity"] == "medium" else "🟢"
                lines.append(f"  {emoji} [{issue['severity'].upper()}] {issue['message']}")
        else:
            lines.append("\n✅ No major issues detected!")
        
        # Recommendations
        if results["recommendations"]:
            lines.append("\n💡 RECOMMENDATIONS:")
            for rec in results["recommendations"]:
                lines.append(f"  {rec}")
        
        lines.append("\n" + "=" * 70)
        
        return "\n".join(lines)


def main():
    """Main entry point for PDF quality checker"""
    
    import sys
    import argparse
    
    # Set up logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    parser = argparse.ArgumentParser(description="Check PDF quality for RAG system")
    parser.add_argument("pdf_path", help="Path to PDF file or directory")
    parser.add_argument("--output", "-o", help="Output report file")
    
    args = parser.parse_args()
    
    checker = PDFQualityChecker()
    
    pdf_path = Path(args.pdf_path)
    
    if pdf_path.is_dir():
        # Check all PDFs in directory
        pdf_files = list(pdf_path.glob("*.pdf"))
        print(f"\nFound {len(pdf_files)} PDF files\n")
        
        all_results = []
        for pdf_file in pdf_files:
            results = checker.analyze_pdf(str(pdf_file))
            all_results.append(results)
            report = checker.generate_report(results)
            print(report)
            print()
        
        # Summary
        avg_score = sum(r["quality_score"] for r in all_results) / len(all_results)
        print(f"\n📊 OVERALL AVERAGE QUALITY: {avg_score:.1f}/100")
        
    else:
        # Check single PDF
        results = checker.analyze_pdf(str(pdf_path))
        report = checker.generate_report(results)
        
        print(report)
        
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(report)
            print(f"\n✅ Report saved to: {args.output}")


if __name__ == "__main__":
    main()



