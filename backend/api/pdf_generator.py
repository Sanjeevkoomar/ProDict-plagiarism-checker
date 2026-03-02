from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from io import BytesIO
from datetime import datetime
import re


class PDFReportGenerator:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles"""
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=colors.HexColor('#1976d2')
        ))
        
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=14,
            spaceBefore=20,
            spaceAfter=10,
            textColor=colors.HexColor('#333333')
        ))
        
        self.styles.add(ParagraphStyle(
            name='CustomBody',
            parent=self.styles['Normal'],
            fontSize=10,
            spaceAfter=8,
            alignment=TA_JUSTIFY
        ))
        
        self.styles.add(ParagraphStyle(
            name='ScoreText',
            parent=self.styles['Normal'],
            fontSize=16,
            spaceBefore=10,
            spaceAfter=10,
            alignment=TA_CENTER,
            textColor=colors.HexColor('#1976d2')
        ))
    
    def _get_score_color(self, score):
        """Get color based on score value"""
        if score < 30:
            return colors.HexColor('#4caf50')  # Green
        elif score < 70:
            return colors.HexColor('#ff9800')  # Orange
        else:
            return colors.HexColor('#f44336')  # Red
    
    def generate_report(self, analysis_results, filename="analysis_report.pdf"):
        """Generate PDF report from analysis results"""
        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=72
        )
        
        story = []
        
        # Title
        story.append(Paragraph("Document Analysis Report", self.styles['CustomTitle']))
        story.append(Spacer(1, 12))
        
        # Report metadata
        report_date = datetime.now().strftime("%B %d, %Y at %H:%M")
        story.append(Paragraph(f"<b>Generated:</b> {report_date}", self.styles['CustomBody']))
        story.append(Paragraph(f"<b>File:</b> {analysis_results.get('filename', 'Unknown')}", self.styles['CustomBody']))
        story.append(Spacer(1, 20))
        
        # Overall Score Section
        story.append(Paragraph("Overall Analysis Score", self.styles['SectionHeader']))
        overall_score = analysis_results.get('overall_score', 0)
        score_color = self._get_score_color(overall_score)
        
        score_table_data = [
            [Paragraph(f"<font size='24' color='{score_color}'><b>{overall_score}%</b></font>", self.styles['ScoreText'])]
        ]
        score_table = Table(score_table_data, colWidths=[4*inch])
        score_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('BOX', (0, 0), (-1, -1), 2, score_color),
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f5f5f5')),
            ('TOPPADDING', (0, 0), (-1, -1), 15),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 15),
        ]))
        story.append(score_table)
        story.append(Spacer(1, 15))
        
        # Score Breakdown Section
        if 'analysis_breakdown' in analysis_results:
            story.append(Paragraph("Score Breakdown", self.styles['SectionHeader']))
            breakdown = analysis_results['analysis_breakdown']
            
            originality = breakdown.get('originality_score', 0)
            grammar = breakdown.get('grammar_score', 0)
            writing = breakdown.get('writing_quality', 0)
            
            breakdown_data = [
                ['Component', 'Score', 'Weight', 'Contribution'],
                ['Originality (Human-written)', f"{originality}%", '50%', f"{int(originality * 0.5)}%"],
                ['Grammar Quality', f"{grammar}%", '25%', f"{int(grammar * 0.25)}%"],
                ['Writing Quality', f"{writing}%", '25%', f"{int(writing * 0.25)}%"],
                ['', '', '', ''],
                ['Overall Quality Score', '', '', f"{overall_score}%"],
            ]
            
            breakdown_table = Table(breakdown_data, colWidths=[2.2*inch, 1*inch, 1*inch, 1.3*inch])
            breakdown_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1976d2')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -2), 1, colors.HexColor('#dddddd')),
                ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#e8f5e9')),
                ('LINEABOVE', (0, -1), (-1, -1), 2, colors.HexColor('#1976d2')),
            ]))
            story.append(breakdown_table)
            story.append(Spacer(1, 10))
            
            # Interpretation
            if overall_score >= 80:
                interpretation = "Excellent - Document shows high originality and writing quality."
            elif overall_score >= 60:
                interpretation = "Good - Document is acceptable with minor areas for improvement."
            elif overall_score >= 40:
                interpretation = "Fair - Document needs improvement in some areas."
            else:
                interpretation = "Needs Work - Document requires significant revision."
            
            story.append(Paragraph(f"<b>Interpretation:</b> {interpretation}", self.styles['CustomBody']))
        
        story.append(Spacer(1, 20))
        
        # File Information Section
        if 'file_info' in analysis_results:
            story.append(Paragraph("Document Information", self.styles['SectionHeader']))
            file_info = analysis_results['file_info']
            
            info_data = [
                ['Word Count', str(file_info.get('word_count', 'N/A'))],
                ['Character Count', str(file_info.get('char_count', 'N/A'))],
                ['Estimated Pages', str(file_info.get('pages', 'N/A'))],
            ]
            
            info_table = Table(info_data, colWidths=[2.5*inch, 3*inch])
            info_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e3f2fd')),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#dddddd')),
            ]))
            story.append(info_table)
            story.append(Spacer(1, 20))
        
        # AI Detection Section
        if 'ai_detection' in analysis_results:
            story.append(Paragraph("AI-Generated Text Detection", self.styles['SectionHeader']))
            ai_data = analysis_results['ai_detection']
            ai_probability = ai_data.get('ai_probability', 0)
            ai_color = self._get_score_color(ai_probability)
            
            ai_table_data = [
                ['AI Probability', f"{ai_probability}%"],
                ['Classification', 'AI Generated' if ai_data.get('is_ai_generated', False) else 'Human Written'],
            ]
            
            if 'features' in ai_data:
                features = ai_data['features']
                ai_table_data.extend([
                    ['Avg Sentence Length', f"{features.get('avg_sentence_length', 0):.2f} words"],
                    ['Vocabulary Richness', f"{features.get('vocabulary_richness', 0):.2%}"],
                    ['Repetition Score', f"{features.get('repetition_score', 0):.2%}"],
                    ['Punctuation Density', f"{features.get('punctuation_density', 0):.2%}"],
                ])
            
            ai_table = Table(ai_table_data, colWidths=[2.5*inch, 3*inch])
            ai_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e3f2fd')),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#dddddd')),
            ]))
            story.append(ai_table)
            story.append(Spacer(1, 20))
        
        # Grammar Check Section
        if 'grammar_check' in analysis_results:
            story.append(Paragraph("Grammar Analysis", self.styles['SectionHeader']))
            grammar_data = analysis_results['grammar_check']
            error_count = grammar_data.get('error_count', 0)
            
            grammar_summary = [
                ['Total Errors Found', str(error_count)],
                ['Text Length', f"{grammar_data.get('text_length', 0)} characters"],
            ]
            
            if grammar_data.get('warning'):
                grammar_summary.append(['Note', grammar_data['warning']])
            
            grammar_table = Table(grammar_summary, colWidths=[2.5*inch, 3*inch])
            grammar_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#fff3e0')),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#dddddd')),
            ]))
            story.append(grammar_table)
            story.append(Spacer(1, 10))
            
            # List grammar errors
            errors = grammar_data.get('errors', [])
            if errors:
                story.append(Paragraph("Detailed Grammar Issues:", self.styles['CustomBody']))
                for i, error in enumerate(errors[:10], 1):  # Limit to first 10 errors
                    error_text = f"<b>{i}.</b> {error.get('message', 'Unknown error')}"
                    if error.get('replacements'):
                        suggestions = ', '.join(error['replacements'][:3])
                        error_text += f" <i>(Suggestions: {suggestions})</i>"
                    story.append(Paragraph(error_text, self.styles['CustomBody']))
                
                if len(errors) > 10:
                    story.append(Paragraph(f"<i>... and {len(errors) - 10} more errors</i>", self.styles['CustomBody']))
            story.append(Spacer(1, 20))
        
        # Text Preview Section
        if 'text_preview' in analysis_results:
            story.append(Paragraph("Analyzed Text Preview", self.styles['SectionHeader']))
            preview = analysis_results['text_preview'][:1000]
            if len(analysis_results.get('text_preview', '')) > 1000:
                preview += "..."
            story.append(Paragraph(preview, self.styles['CustomBody']))
            story.append(Spacer(1, 20))
        
        # Summary and Recommendations
        story.append(Paragraph("Summary & Recommendations", self.styles['SectionHeader']))
        
        recommendations = []
        if 'ai_detection' in analysis_results:
            ai_prob = analysis_results['ai_detection'].get('ai_probability', 0)
            if ai_prob > 70:
                recommendations.append("• High AI probability detected. Consider reviewing for originality.")
            elif ai_prob > 40:
                recommendations.append("• Moderate AI indicators found. Manual review recommended.")
            else:
                recommendations.append("• Low AI probability. Text appears to be human-written.")
        
        if 'grammar_check' in analysis_results:
            errors = analysis_results['grammar_check'].get('error_count', 0)
            if errors > 10:
                recommendations.append("• Significant grammar issues found. Thorough proofreading recommended.")
            elif errors > 0:
                recommendations.append(f"• {errors} grammar issue(s) found. Review suggested corrections.")
            else:
                recommendations.append("• No grammar issues detected.")
        
        for rec in recommendations:
            story.append(Paragraph(rec, self.styles['CustomBody']))
        
        # Footer
        story.append(Spacer(1, 30))
        story.append(Paragraph(
            "<i>This report was generated by Plagiarism Detection System</i>",
            ParagraphStyle('Footer', parent=self.styles['Normal'], fontSize=8, alignment=TA_CENTER, textColor=colors.gray)
        ))
        
        # Build PDF
        doc.build(story)
        buffer.seek(0)
        return buffer
    
    def generate_highlighted_report(self, analysis_results, highlighted_data):
        """
        Generate PDF report with highlighted text showing AI-generated sections
        and grammar errors with different colors.
        
        Color Legend:
        - Red background: Likely AI-generated text (score >= 50)
        - Orange background: Possibly AI-generated text (score 30-49)
        - Yellow highlight: Grammar errors
        - Green: Human-written text
        """
        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=50,
            leftMargin=50,
            topMargin=50,
            bottomMargin=50
        )
        
        story = []
        
        # Title
        story.append(Paragraph("Document Analysis Report", self.styles['CustomTitle']))
        story.append(Paragraph("With Highlighted Issues", 
                              ParagraphStyle('Subtitle', parent=self.styles['Normal'], 
                                           fontSize=12, alignment=TA_CENTER, 
                                           textColor=colors.gray, spaceAfter=20)))
        
        # Report metadata
        report_date = datetime.now().strftime("%B %d, %Y at %H:%M")
        story.append(Paragraph(f"<b>Generated:</b> {report_date}", self.styles['CustomBody']))
        story.append(Paragraph(f"<b>File:</b> {analysis_results.get('filename', 'Unknown')}", self.styles['CustomBody']))
        story.append(Spacer(1, 15))
        
        # Color Legend
        story.append(Paragraph("Color Legend", self.styles['SectionHeader']))
        legend_data = [
            ['Color', 'Meaning'],
            ['■ Red', 'Likely AI-Generated Text (High Probability)'],
            ['■ Orange', 'Possibly AI-Generated Text (Medium Probability)'],
            ['■ Yellow', 'Grammar/Spelling Errors'],
            ['■ Green', 'Human-Written Text (Low AI Probability)'],
        ]
        legend_table = Table(legend_data, colWidths=[1.2*inch, 4.5*inch])
        legend_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1976d2')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('TEXTCOLOR', (0, 1), (0, 1), colors.HexColor('#d32f2f')),
            ('TEXTCOLOR', (0, 2), (0, 2), colors.HexColor('#f57c00')),
            ('TEXTCOLOR', (0, 3), (0, 3), colors.HexColor('#fbc02d')),
            ('TEXTCOLOR', (0, 4), (0, 4), colors.HexColor('#388e3c')),
            ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#dddddd')),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ]))
        story.append(legend_table)
        story.append(Spacer(1, 15))
        
        # Overall Score
        overall_score = analysis_results.get('overall_score', 0)
        score_color = self._get_score_color(100 - overall_score)  # Invert for quality
        story.append(Paragraph(f"<b>Overall Quality Score:</b> <font color='{score_color}'><b>{overall_score}%</b></font>", 
                              self.styles['CustomBody']))
        
        # Score Breakdown
        if 'analysis_breakdown' in analysis_results:
            breakdown = analysis_results['analysis_breakdown']
            story.append(Paragraph(
                f"Originality: {breakdown.get('originality_score', 0)}% | "
                f"Grammar: {breakdown.get('grammar_score', 0)}% | "
                f"Writing Quality: {breakdown.get('writing_quality', 0)}%",
                self.styles['CustomBody']
            ))
        story.append(Spacer(1, 20))
        
        # Statistics Summary
        story.append(Paragraph("Analysis Summary", self.styles['SectionHeader']))
        sentences = highlighted_data.get('sentences', [])
        grammar_errors = highlighted_data.get('grammar_errors', [])
        
        ai_high = sum(1 for s in sentences if s.get('classification') == 'likely_ai')
        ai_medium = sum(1 for s in sentences if s.get('classification') == 'possibly_ai')
        human = sum(1 for s in sentences if s.get('classification') == 'likely_human')
        total_sentences = len([s for s in sentences if s.get('classification') != 'too_short'])
        
        summary_data = [
            ['Metric', 'Count', 'Percentage'],
            ['Total Sentences Analyzed', str(total_sentences), '100%'],
            ['Likely AI-Generated', str(ai_high), f"{(ai_high/max(total_sentences,1)*100):.1f}%"],
            ['Possibly AI-Generated', str(ai_medium), f"{(ai_medium/max(total_sentences,1)*100):.1f}%"],
            ['Likely Human-Written', str(human), f"{(human/max(total_sentences,1)*100):.1f}%"],
            ['Grammar Errors', str(len(grammar_errors)), '-'],
        ]
        
        summary_table = Table(summary_data, colWidths=[2.5*inch, 1.5*inch, 1.5*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1976d2')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BACKGROUND', (0, 2), (-1, 2), colors.HexColor('#ffcdd2')),
            ('BACKGROUND', (0, 3), (-1, 3), colors.HexColor('#ffe0b2')),
            ('BACKGROUND', (0, 4), (-1, 4), colors.HexColor('#c8e6c9')),
            ('BACKGROUND', (0, 5), (-1, 5), colors.HexColor('#fff9c4')),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#dddddd')),
            ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
        ]))
        story.append(summary_table)
        story.append(Spacer(1, 25))
        
        # Page break before highlighted text
        story.append(PageBreak())
        
        # Highlighted Document Section
        story.append(Paragraph("Your Document with Highlighted Issues", self.styles['CustomTitle']))
        story.append(Spacer(1, 15))
        
        # Build highlighted text
        full_text = highlighted_data.get('full_text', '')
        if full_text and sentences:
            highlighted_html = self._build_highlighted_text(full_text, sentences, grammar_errors)
            
            # Create paragraph style for highlighted text
            highlight_style = ParagraphStyle(
                'HighlightedText',
                parent=self.styles['Normal'],
                fontSize=10,
                leading=16,
                spaceAfter=12,
                alignment=TA_JUSTIFY
            )
            
            # Split into paragraphs for better formatting
            paragraphs = highlighted_html.split('<br/><br/>')
            for para in paragraphs:
                if para.strip():
                    try:
                        story.append(Paragraph(para, highlight_style))
                        story.append(Spacer(1, 6))
                    except Exception:
                        # If paragraph fails, try plain text
                        clean_para = re.sub(r'<[^>]+>', '', para)
                        story.append(Paragraph(clean_para, highlight_style))
                        story.append(Spacer(1, 6))
        
        story.append(Spacer(1, 30))
        
        # Grammar Errors Detail Section
        if grammar_errors:
            story.append(PageBreak())
            story.append(Paragraph("Grammar Errors Detail", self.styles['SectionHeader']))
            story.append(Spacer(1, 10))
            
            for i, error in enumerate(grammar_errors[:20], 1):
                error_text = error.get('message', 'Unknown error')
                replacements = error.get('replacements', [])
                
                # Get context from full text
                offset = error.get('offset', 0)
                length = error.get('length', 0)
                context_start = max(0, offset - 30)
                context_end = min(len(full_text), offset + length + 30)
                context = full_text[context_start:context_end]
                
                error_para = f"<b>{i}. {error_text}</b><br/>"
                if context:
                    # Highlight the error in context
                    error_word = full_text[offset:offset+length] if offset + length <= len(full_text) else ''
                    error_para += f"<i>Context:</i> \"...{self._escape_html(context)}...\"<br/>"
                if replacements:
                    error_para += f"<i>Suggestions:</i> {', '.join(replacements[:3])}"
                
                story.append(Paragraph(error_para, self.styles['CustomBody']))
                story.append(Spacer(1, 8))
            
            if len(grammar_errors) > 20:
                story.append(Paragraph(f"<i>... and {len(grammar_errors) - 20} more errors</i>", 
                                      self.styles['CustomBody']))
        
        # Footer
        story.append(Spacer(1, 30))
        story.append(Paragraph(
            "<i>This report was generated by Plagiarism Detection System</i>",
            ParagraphStyle('Footer', parent=self.styles['Normal'], fontSize=8, 
                          alignment=TA_CENTER, textColor=colors.gray)
        ))
        
        # Build PDF
        doc.build(story)
        buffer.seek(0)
        return buffer
    
    def _escape_html(self, text):
        """Escape HTML special characters"""
        return (text
                .replace('&', '&amp;')
                .replace('<', '&lt;')
                .replace('>', '&gt;')
                .replace('"', '&quot;'))
    
    def _build_highlighted_text(self, full_text, sentences, grammar_errors):
        """
        Build HTML-formatted text with color highlights.
        """
        # Create a list of markers for positions
        markers = []
        
        # Add sentence markers
        for sent in sentences:
            classification = sent.get('classification', 'likely_human')
            if classification == 'likely_ai':
                bg_color = '#ffcdd2'  # Light red
                text_note = ' [AI]'
            elif classification == 'possibly_ai':
                bg_color = '#ffe0b2'  # Light orange
                text_note = ' [?AI]'
            elif classification == 'likely_human':
                bg_color = '#c8e6c9'  # Light green
                text_note = ''
            else:
                bg_color = None
                text_note = ''
            
            if bg_color:
                markers.append({
                    'start': sent['start'],
                    'end': sent['end'],
                    'type': 'sentence',
                    'bg_color': bg_color,
                    'text_note': text_note,
                    'priority': 1
                })
        
        # Add grammar error markers (higher priority)
        for error in grammar_errors:
            offset = error.get('offset', 0)
            length = error.get('length', 1)
            markers.append({
                'start': offset,
                'end': offset + length,
                'type': 'grammar',
                'bg_color': '#fff176',  # Yellow
                'text_note': ' [GRAMMAR]',
                'priority': 2
            })
        
        # Sort markers by start position
        markers.sort(key=lambda x: (x['start'], -x['priority']))
        
        # Build highlighted HTML
        result = []
        current_pos = 0
        
        # Process text character by character with markers
        processed_ranges = []
        
        for marker in markers:
            start = marker['start']
            end = marker['end']
            
            # Skip if already processed
            if any(start >= pr[0] and start < pr[1] for pr in processed_ranges):
                continue
            
            # Add text before this marker
            if start > current_pos:
                plain_text = self._escape_html(full_text[current_pos:start])
                result.append(plain_text)
            
            # Add highlighted text
            highlighted_text = self._escape_html(full_text[start:end])
            result.append(f'<font backColor="{marker["bg_color"]}">{highlighted_text}</font>')
            
            current_pos = end
            processed_ranges.append((start, end))
        
        # Add remaining text
        if current_pos < len(full_text):
            result.append(self._escape_html(full_text[current_pos:]))
        
        # Join and convert newlines to HTML breaks
        html_text = ''.join(result)
        html_text = html_text.replace('\n\n', '<br/><br/>').replace('\n', '<br/>')
        
        return html_text
    
    def generate_detailed_report(self, document_analysis, filename):
        """
        Generate detailed page-by-page PDF report with:
        - Per-page AI detection, grammar, and quality scores
        - Highlighted problematic sentences
        - Corrections for each mistake
        - Suggestions to reach 100% quality
        """
        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=40,
            leftMargin=40,
            topMargin=40,
            bottomMargin=40
        )
        
        story = []
        
        # === TITLE PAGE ===
        story.append(Paragraph("Detailed Document Analysis Report", self.styles['CustomTitle']))
        story.append(Spacer(1, 10))
        story.append(Paragraph(
            f"<i>Page-by-Page Analysis with Corrections</i>",
            ParagraphStyle('Subtitle', parent=self.styles['Normal'], 
                          fontSize=12, alignment=TA_CENTER, textColor=colors.gray)
        ))
        story.append(Spacer(1, 20))
        
        # Report info
        report_date = datetime.now().strftime("%B %d, %Y at %H:%M")
        story.append(Paragraph(f"<b>File:</b> {filename}", self.styles['CustomBody']))
        story.append(Paragraph(f"<b>Generated:</b> {report_date}", self.styles['CustomBody']))
        story.append(Paragraph(f"<b>Total Pages:</b> {document_analysis['total_pages']}", self.styles['CustomBody']))
        story.append(Spacer(1, 20))
        
        # === COLOR LEGEND ===
        story.append(Paragraph("Color Legend", self.styles['SectionHeader']))
        legend_data = [
            ['Color', 'Issue Type', 'Description'],
            ['■ Red', 'AI-Generated', 'Likely written by AI (High confidence)'],
            ['■ Orange', 'Possibly AI', 'May contain AI content (Medium confidence)'],
            ['■ Yellow', 'Grammar Error', 'Spelling, grammar, or punctuation issues'],
            ['■ Blue', 'Plagiarism', 'Content matching external sources'],
            ['■ Green', 'Original', 'Human-written, no issues detected'],
        ]
        legend_table = Table(legend_data, colWidths=[0.8*inch, 1.2*inch, 3.5*inch])
        legend_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1976d2')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('TEXTCOLOR', (0, 1), (0, 1), colors.HexColor('#d32f2f')),
            ('TEXTCOLOR', (0, 2), (0, 2), colors.HexColor('#f57c00')),
            ('TEXTCOLOR', (0, 3), (0, 3), colors.HexColor('#fbc02d')),
            ('TEXTCOLOR', (0, 4), (0, 4), colors.HexColor('#1976d2')),
            ('TEXTCOLOR', (0, 5), (0, 5), colors.HexColor('#388e3c')),
            ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#dddddd')),
        ]))
        story.append(legend_table)
        story.append(Spacer(1, 25))
        
        # === OVERALL SCORES ===
        story.append(Paragraph("Overall Document Scores", self.styles['SectionHeader']))
        avg_scores = document_analysis['average_scores']
        
        overall_quality = avg_scores['quality']
        quality_color = self._get_score_color(100 - overall_quality)
        
        scores_data = [
            ['Metric', 'Score', 'Status'],
            ['Overall Quality', f"{overall_quality}%", self._get_status_text(overall_quality)],
            ['Originality (Human-written)', f"{avg_scores['originality']}%", self._get_status_text(avg_scores['originality'])],
            ['Grammar Quality', f"{avg_scores['grammar']}%", self._get_status_text(avg_scores['grammar'])],
            ['AI Probability', f"{avg_scores['ai_probability']}%", self._get_ai_status(avg_scores['ai_probability'])],
        ]
        
        scores_table = Table(scores_data, colWidths=[2.5*inch, 1.5*inch, 1.5*inch])
        scores_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1976d2')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#dddddd')),
            ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
        ]))
        story.append(scores_table)
        story.append(Spacer(1, 15))
        
        # Statistics
        story.append(Paragraph(
            f"<b>Total Issues Found:</b> {document_analysis['total_issues']} | "
            f"<b>AI Sentences:</b> {document_analysis['total_ai_sentences']} | "
            f"<b>Grammar Errors:</b> {document_analysis['total_grammar_errors']}",
            self.styles['CustomBody']
        ))
        story.append(Spacer(1, 20))
        
        # === PROBLEM PAGES SUMMARY ===
        if document_analysis['worst_pages']:
            story.append(Paragraph("Pages Reducing Your Score", self.styles['SectionHeader']))
            story.append(Paragraph(
                "<i>These pages have the lowest quality scores and need attention:</i>",
                self.styles['CustomBody']
            ))
            
            worst_data = [['Page', 'Quality Score', 'AI Score', 'Grammar Errors']]
            for wp in document_analysis['worst_pages']:
                worst_data.append([
                    f"Page {wp['page']}",
                    f"{wp['quality_score']}%",
                    f"{wp['ai_score']}%",
                    str(wp['grammar_errors'])
                ])
            
            worst_table = Table(worst_data, colWidths=[1.2*inch, 1.5*inch, 1.2*inch, 1.5*inch])
            worst_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f44336')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#ffebee')),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#dddddd')),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ]))
            story.append(worst_table)
            story.append(Spacer(1, 20))
        
        # === SUGGESTIONS TO REACH 100% ===
        story.append(Paragraph("How to Improve Your Document to 100%", self.styles['SectionHeader']))
        
        for suggestion in document_analysis['overall_suggestions']:
            priority_color = {
                'high': '#d32f2f',
                'medium': '#f57c00',
                'low': '#388e3c'
            }.get(suggestion['priority'], '#333333')
            
            story.append(Paragraph(
                f"<font color='{priority_color}'><b>[{suggestion['priority'].upper()}]</b></font> "
                f"<b>{suggestion['category']}:</b> {suggestion['suggestion']}",
                self.styles['CustomBody']
            ))
            
            if suggestion.get('tips'):
                for tip in suggestion['tips']:
                    story.append(Paragraph(f"    • {tip}", self.styles['CustomBody']))
            story.append(Spacer(1, 8))
        
        # === PAGE-BY-PAGE ANALYSIS ===
        story.append(PageBreak())
        story.append(Paragraph("Page-by-Page Detailed Analysis", self.styles['CustomTitle']))
        
        for page_analysis in document_analysis['pages_analysis']:
            page_num = page_analysis['page_number']
            
            # Page header
            story.append(Paragraph(f"Page {page_num}", self.styles['SectionHeader']))
            
            # Page scores
            page_scores_data = [
                ['Quality', 'AI Prob.', 'Grammar', 'Issues'],
                [
                    f"{page_analysis['quality_score']}%",
                    f"{page_analysis['ai_score']}%",
                    f"{page_analysis['grammar_score']}%",
                    str(len(page_analysis['issues']))
                ]
            ]
            page_scores_table = Table(page_scores_data, colWidths=[1.3*inch, 1.3*inch, 1.3*inch, 1.3*inch])
            
            # Color the quality score cell based on value
            quality_bg = self._get_score_bg_color(page_analysis['quality_score'])
            page_scores_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e3f2fd')),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('BACKGROUND', (0, 1), (0, 1), quality_bg),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
                ('TOPPADDING', (0, 0), (-1, -1), 5),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#dddddd')),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ]))
            story.append(page_scores_table)
            story.append(Spacer(1, 10))
            
            # Highlighted text for this page
            if page_analysis.get('text'):
                story.append(Paragraph("<b>Page Content with Highlights:</b>", self.styles['CustomBody']))
                highlighted_text = self._build_page_highlighted_text(
                    page_analysis['text'],
                    page_analysis['sentences_analysis'],
                    page_analysis['issues']
                )
                
                highlight_style = ParagraphStyle(
                    'PageHighlight',
                    parent=self.styles['Normal'],
                    fontSize=9,
                    leading=14,
                    spaceAfter=8,
                    leftIndent=10,
                    rightIndent=10,
                    backColor=colors.HexColor('#fafafa'),
                    borderColor=colors.HexColor('#dddddd'),
                    borderWidth=1,
                    borderPadding=5
                )
                
                try:
                    story.append(Paragraph(highlighted_text[:3000], highlight_style))
                except:
                    # Fallback to plain text
                    story.append(Paragraph(
                        self._escape_html(page_analysis['text'][:1000]),
                        highlight_style
                    ))
                story.append(Spacer(1, 10))
            
            # Issues on this page (only grammar issues, not AI-generated)
            grammar_issues = [issue for issue in page_analysis['issues'] if issue['type'] == 'grammar']
            if grammar_issues:
                story.append(Paragraph("<b>Grammar Issues Found on This Page:</b>", self.styles['CustomBody']))
                
                for i, issue in enumerate(grammar_issues[:10], 1):
                    issue_color = '#f57c00'  # Orange for grammar
                    
                    story.append(Paragraph(
                        f"⚡ <font color='{issue_color}'><b>[GRAMMAR]</b></font> "
                        f"{issue['message']}",
                        self.styles['CustomBody']
                    ))
                    
                    # Show the problematic text
                    if issue.get('original'):
                        story.append(Paragraph(
                            f"    <i>\"...{self._escape_html(issue['original'][:100])}...\"</i>",
                            self.styles['CustomBody']
                        ))
                
                if len(grammar_issues) > 10:
                    story.append(Paragraph(
                        f"<i>... and {len(grammar_issues) - 10} more grammar issues</i>",
                        self.styles['CustomBody']
                    ))
                story.append(Spacer(1, 10))
            
            # Corrections for this page
            if page_analysis['corrections']:
                story.append(Paragraph("<b>Corrections:</b>", self.styles['CustomBody']))
                
                for correction in page_analysis['corrections'][:8]:
                    orig = self._escape_html(correction['original'][:50])
                    corr = self._escape_html(correction['correction'][:50])
                    
                    story.append(Paragraph(
                        f"    ✗ <font backColor='#ffcdd2'>{orig}</font> → "
                        f"✓ <font backColor='#c8e6c9'>{corr}</font>",
                        self.styles['CustomBody']
                    ))
                    
                    if correction.get('explanation'):
                        story.append(Paragraph(
                            f"      <i>({correction['explanation'][:80]})</i>",
                            ParagraphStyle('Small', parent=self.styles['Normal'], fontSize=8, textColor=colors.gray)
                        ))
                
                if len(page_analysis['corrections']) > 8:
                    story.append(Paragraph(
                        f"<i>... and {len(page_analysis['corrections']) - 8} more corrections</i>",
                        self.styles['CustomBody']
                    ))
            
            # Page suggestions
            if page_analysis['suggestions']:
                story.append(Paragraph("<b>Suggestions for This Page:</b>", self.styles['CustomBody']))
                for suggestion in page_analysis['suggestions'][:3]:
                    story.append(Paragraph(
                        f"    💡 {suggestion['suggestion']}",
                        self.styles['CustomBody']
                    ))
            
            story.append(Spacer(1, 20))
            
            # Add page break every 2 pages of report
            if page_num % 2 == 0 and page_num < len(document_analysis['pages_analysis']):
                story.append(PageBreak())
        
        # === FOOTER ===
        story.append(Spacer(1, 30))
        story.append(Paragraph(
            "<i>Report generated by Plagiarism Detection System</i>",
            ParagraphStyle('Footer', parent=self.styles['Normal'], 
                          fontSize=8, alignment=TA_CENTER, textColor=colors.gray)
        ))
        
        # Build PDF
        doc.build(story)
        buffer.seek(0)
        return buffer
    
    def _get_status_text(self, score):
        """Get status text based on score"""
        if score >= 90:
            return "Excellent"
        elif score >= 70:
            return "Good"
        elif score >= 50:
            return "Needs Improvement"
        else:
            return "Poor"
    
    def _get_ai_status(self, ai_score):
        """Get AI status text"""
        if ai_score < 20:
            return "Human Written"
        elif ai_score < 50:
            return "Mixed Content"
        else:
            return "Likely AI"
    
    def _get_score_bg_color(self, score):
        """Get background color for score cell"""
        if score >= 80:
            return colors.HexColor('#c8e6c9')  # Light green
        elif score >= 60:
            return colors.HexColor('#fff9c4')  # Light yellow
        elif score >= 40:
            return colors.HexColor('#ffe0b2')  # Light orange
        else:
            return colors.HexColor('#ffcdd2')  # Light red
    
    def _build_page_highlighted_text(self, text, sentences_analysis, issues):
        """Build highlighted HTML for a single page"""
        if not text:
            return ""
        
        # Create markers from sentences and issues
        markers = []
        
        for sent in sentences_analysis:
            if sent.get('classification') == 'likely_ai':
                markers.append({
                    'start': sent['start'],
                    'end': sent['end'],
                    'bg_color': '#ffcdd2',  # Red
                    'priority': 1
                })
            elif sent.get('classification') == 'possibly_ai':
                markers.append({
                    'start': sent['start'],
                    'end': sent['end'],
                    'bg_color': '#ffe0b2',  # Orange
                    'priority': 1
                })
        
        for issue in issues:
            if issue['type'] == 'grammar':
                markers.append({
                    'start': issue.get('offset', 0),
                    'end': issue.get('offset', 0) + issue.get('length', 1),
                    'bg_color': '#fff176',  # Yellow
                    'priority': 2
                })
        
        # Sort and apply markers
        markers.sort(key=lambda x: (x['start'], -x['priority']))
        
        result = []
        current_pos = 0
        processed_ranges = []
        
        for marker in markers:
            start = max(marker['start'], 0)
            end = min(marker['end'], len(text))
            
            if any(start >= pr[0] and start < pr[1] for pr in processed_ranges):
                continue
            
            if start > current_pos:
                result.append(self._escape_html(text[current_pos:start]))
            
            highlighted = self._escape_html(text[start:end])
            result.append(f'<font backColor="{marker["bg_color"]}">{highlighted}</font>')
            
            current_pos = end
            processed_ranges.append((start, end))
        
        if current_pos < len(text):
            result.append(self._escape_html(text[current_pos:]))
        
        return ''.join(result).replace('\n', '<br/>')
