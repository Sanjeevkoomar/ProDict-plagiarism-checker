import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import re
from collections import Counter
import math

class PlagiarismDetector:
    def __init__(self):
        # Lazy initialization flags
        self._model = None
        self._grammar_tool = None
        self._grammar_tool_error = None
    
    @property
    def model(self):
        """Lazy load the sentence transformer model"""
        if self._model is None:
            self._model = SentenceTransformer('all-MiniLM-L6-v2')
        return self._model
    
    @property
    def grammar_tool(self):
        """Lazy load the grammar tool (requires Java)"""
        if self._grammar_tool is None and self._grammar_tool_error is None:
            try:
                import language_tool_python
                self._grammar_tool = language_tool_python.LanguageTool('en-US')
            except (ModuleNotFoundError, Exception) as e:
                self._grammar_tool_error = str(e)
        return self._grammar_tool
    
    def generate_embeddings(self, texts):
        """Convert texts to numerical embeddings"""
        return self.model.encode(texts)
    
    def calculate_similarity_matrix(self, embeddings):
        """Calculate cosine similarity between all text pairs"""
        return cosine_similarity(embeddings)
    
    def detect_plagiarism(self, texts, threshold=0.8):
        """
        Detect plagiarism between multiple texts
        Returns similarity matrix and flagged pairs
        """
        if len(texts) < 2:
            return {"error": "Need at least 2 texts for comparison"}
        
        # Generate embeddings
        embeddings = self.generate_embeddings(texts)
        
        # Calculate similarity matrix
        similarity_matrix = self.calculate_similarity_matrix(embeddings)
        
        # Find plagiarism pairs above threshold
        clone_pairs = []
        n_texts = len(texts)
        
        for i in range(n_texts):
            for j in range(i+1, n_texts):
                similarity = similarity_matrix[i][j]
                if similarity >= threshold:
                    clone_pairs.append({
                        'text1_index': i,
                        'text2_index': j,
                        'similarity': float(similarity),
                        'is_plagiarized': True
                    })
        
        return {
            'similarity_matrix': similarity_matrix.tolist(),
            'clone_pairs': clone_pairs,
            'threshold': threshold
        }
    
    def detect_ai_generated(self, text):
        """
        Advanced AI text detection based on multiple linguistic features.
        Uses burstiness, perplexity indicators, and writing pattern analysis.
        """
        if not text or len(text.strip()) < 100:
            return {
                'ai_probability': 0,
                'features': {},
                'is_ai_generated': False,
                'confidence': 'low',
                'note': 'Text too short for reliable analysis'
            }
        
        # Calculate comprehensive features
        features = {
            'avg_sentence_length': self._avg_sentence_length(text),
            'sentence_length_variance': self._sentence_length_variance(text),
            'vocabulary_richness': self._vocabulary_richness(text),
            'hapax_ratio': self._hapax_legomena_ratio(text),
            'repetition_score': self._repetition_score(text),
            'punctuation_diversity': self._punctuation_diversity(text),
            'sentence_starter_diversity': self._sentence_starter_diversity(text),
            'avg_word_length': self._avg_word_length(text),
            'complex_word_ratio': self._complex_word_ratio(text),
            'paragraph_consistency': self._paragraph_consistency(text),
        }
        
        # Calculate AI probability using weighted scoring
        ai_score = self._calculate_ai_score_advanced(features)
        
        # Determine confidence level
        text_length = len(text.split())
        if text_length < 200:
            confidence = 'low'
        elif text_length < 500:
            confidence = 'medium'
        else:
            confidence = 'high'
        
        return {
            'ai_probability': ai_score,
            'features': features,
            'is_ai_generated': ai_score > 60,
            'confidence': confidence
        }
    
    def _sentence_length_variance(self, text):
        """Calculate variance in sentence lengths - AI tends to be more uniform"""
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        if len(sentences) < 2:
            return 0
        lengths = [len(s.split()) for s in sentences]
        mean = sum(lengths) / len(lengths)
        variance = sum((l - mean) ** 2 for l in lengths) / len(lengths)
        return math.sqrt(variance)  # Standard deviation
    
    def _hapax_legomena_ratio(self, text):
        """Ratio of words that appear only once - human text typically has more"""
        words = re.findall(r'\b[a-zA-Z]+\b', text.lower())
        if not words:
            return 0
        word_counts = Counter(words)
        hapax = sum(1 for count in word_counts.values() if count == 1)
        return hapax / len(word_counts) if word_counts else 0
    
    def _punctuation_diversity(self, text):
        """Measure variety of punctuation used"""
        punctuation_types = set(char for char in text if char in '.,;:!?"\'-()[]{}')
        # Normalize by text length
        return min(len(punctuation_types) / 10, 1.0)
    
    def _sentence_starter_diversity(self, text):
        """Check diversity of sentence starters - AI often uses similar patterns"""
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip() and len(s.split()) > 0]
        if len(sentences) < 3:
            return 1.0
        
        starters = []
        for s in sentences:
            words = s.split()
            if words:
                # Get first 1-2 words as starter pattern
                starter = ' '.join(words[:min(2, len(words))]).lower()
                starters.append(starter)
        
        unique_starters = len(set(starters))
        return unique_starters / len(starters) if starters else 1.0
    
    def _avg_word_length(self, text):
        """Calculate average word length"""
        words = re.findall(r'\b[a-zA-Z]+\b', text)
        if not words:
            return 0
        return sum(len(w) for w in words) / len(words)
    
    def _complex_word_ratio(self, text):
        """Ratio of complex words (3+ syllables) - indicates writing sophistication"""
        words = re.findall(r'\b[a-zA-Z]+\b', text.lower())
        if not words:
            return 0
        
        def count_syllables(word):
            word = word.lower()
            vowels = 'aeiouy'
            count = 0
            prev_vowel = False
            for char in word:
                is_vowel = char in vowels
                if is_vowel and not prev_vowel:
                    count += 1
                prev_vowel = is_vowel
            # Handle silent e
            if word.endswith('e') and count > 1:
                count -= 1
            return max(1, count)
        
        complex_words = sum(1 for w in words if count_syllables(w) >= 3)
        return complex_words / len(words) if words else 0
    
    def _paragraph_consistency(self, text):
        """Check if paragraph lengths are too consistent (AI signature)"""
        paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
        if len(paragraphs) < 2:
            paragraphs = [p.strip() for p in text.split('\n') if p.strip()]
        if len(paragraphs) < 2:
            return 0.5
        
        lengths = [len(p.split()) for p in paragraphs]
        mean = sum(lengths) / len(lengths)
        if mean == 0:
            return 0.5
        variance = sum((l - mean) ** 2 for l in lengths) / len(lengths)
        cv = math.sqrt(variance) / mean  # Coefficient of variation
        return cv
    
    def _calculate_ai_score_advanced(self, features):
        """
        Calculate AI probability using multiple weighted features.
        Returns a score from 0-100.
        """
        score = 0
        weights_total = 0
        
        # 1. Sentence length variance (weight: 15)
        # AI tends to have LOW variance (consistent sentence lengths)
        # Human text typically has variance of 8-15 words
        variance = features.get('sentence_length_variance', 10)
        if variance < 5:
            score += 15  # Very consistent = likely AI
        elif variance < 8:
            score += 10
        elif variance > 20:
            score += 5  # Very inconsistent might also indicate issues
        weights_total += 15
        
        # 2. Vocabulary richness (weight: 15)
        # This alone is NOT a reliable indicator - depends on text type
        vocab = features.get('vocabulary_richness', 0.5)
        # Academic/technical text naturally has lower vocab richness
        # Only flag if extremely low
        if vocab < 0.3:
            score += 10
        elif vocab < 0.4:
            score += 5
        weights_total += 15
        
        # 3. Hapax legomena ratio (weight: 15)
        # Human text typically has 40-60% words appearing only once
        hapax = features.get('hapax_ratio', 0.5)
        if hapax < 0.35:
            score += 15  # Too few unique words
        elif hapax < 0.45:
            score += 8
        weights_total += 15
        
        # 4. Sentence starter diversity (weight: 20)
        # AI often starts sentences similarly
        starter_div = features.get('sentence_starter_diversity', 0.8)
        if starter_div < 0.5:
            score += 20  # Low diversity = likely AI
        elif starter_div < 0.65:
            score += 12
        elif starter_div < 0.75:
            score += 5
        weights_total += 20
        
        # 5. Paragraph consistency (weight: 10)
        # AI tends to create uniform paragraph lengths
        para_cv = features.get('paragraph_consistency', 0.5)
        if para_cv < 0.2:
            score += 10  # Too consistent
        elif para_cv < 0.35:
            score += 5
        weights_total += 10
        
        # 6. Average sentence length (weight: 10)
        # Only flag if suspiciously consistent with AI patterns
        avg_sent = features.get('avg_sentence_length', 15)
        if 16 < avg_sent < 22:
            score += 6  # AI sweet spot, but less weight
        weights_total += 10
        
        # 7. Complex word ratio (weight: 15)
        # AI can use complex words but often in predictable ways
        complex_ratio = features.get('complex_word_ratio', 0.15)
        # Very low OR very high might indicate AI
        if complex_ratio < 0.08 or complex_ratio > 0.35:
            score += 8
        weights_total += 15
        
        # Normalize to 0-100 scale
        normalized_score = (score / weights_total) * 100
        
        # Apply smoothing - avoid extreme values without strong evidence
        if normalized_score > 80:
            normalized_score = 80 + (normalized_score - 80) * 0.5
        if normalized_score < 20:
            normalized_score = 20 - (20 - normalized_score) * 0.5
        
        return int(max(0, min(100, normalized_score)))
    
    def check_grammar(self, text):
        """Check grammar and spelling errors"""
        if self.grammar_tool is None:
            return {
                'error_count': 0,
                'errors': [],
                'text_length': len(text),
                'warning': self._grammar_tool_error or 'Grammar tool not available (Java required)'
            }
        
        matches = self.grammar_tool.check(text)
        
        errors = []
        for match in matches:
            errors.append({
                'message': match.message,
                'replacements': match.replacements[:3],
                'offset': match.offset,
                'length': match.errorLength,
                'category': match.category
            })
        
        return {
            'error_count': len(errors),
            'errors': errors,
            'text_length': len(text)
        }
    
    def _avg_sentence_length(self, text):
        sentences = re.split(r'[.!?]+', text)
        sentences = [s for s in sentences if s.strip()]
        if not sentences:
            return 0
        return sum(len(s.split()) for s in sentences) / len(sentences)
    
    def _vocabulary_richness(self, text):
        words = text.lower().split()
        if not words:
            return 0
        unique_words = set(words)
        return len(unique_words) / len(words)
    
    def _repetition_score(self, text):
        words = text.lower().split()
        if not words:
            return 0
        word_counts = Counter(words)
        repeated_words = sum(1 for count in word_counts.values() if count > 3)
        return repeated_words / len(word_counts) if word_counts else 0
    
    def _punctuation_density(self, text):
        punctuation = sum(1 for char in text if char in '.,;:!?"\'')
        return punctuation / len(text) if text else 0
    
    def analyze_sentences_for_ai(self, text):
        """
        Analyze each sentence individually for AI-generated probability.
        Returns list of sentences with their AI scores and positions.
        """
        if not text or len(text.strip()) < 50:
            return []
        
        # Split into sentences while preserving positions
        sentence_pattern = r'([^.!?]*[.!?]+)'
        matches = list(re.finditer(sentence_pattern, text))
        
        sentences_analysis = []
        
        for match in matches:
            sentence = match.group().strip()
            if len(sentence.split()) < 5:  # Skip very short sentences
                sentences_analysis.append({
                    'text': sentence,
                    'start': match.start(),
                    'end': match.end(),
                    'ai_score': 0,
                    'classification': 'too_short'
                })
                continue
            
            # Calculate AI indicators for this sentence
            score = 0
            
            # Check sentence length (AI tends to write 15-22 word sentences)
            word_count = len(sentence.split())
            if 16 <= word_count <= 22:
                score += 20
            elif 12 <= word_count <= 25:
                score += 10
            
            # Check for common AI patterns
            ai_phrases = [
                'it is important to note',
                'it is worth mentioning',
                'in conclusion',
                'furthermore',
                'moreover',
                'additionally',
                'in this context',
                'it should be noted',
                'as mentioned earlier',
                'as a result',
                'in other words',
                'on the other hand',
                'in summary',
                'to summarize',
                'this suggests that',
                'this indicates that',
                'it can be seen that',
                'it is evident that',
                'plays a crucial role',
                'is of paramount importance',
            ]
            
            sentence_lower = sentence.lower()
            for phrase in ai_phrases:
                if phrase in sentence_lower:
                    score += 25
                    break
            
            # Check for overly formal structure
            formal_starters = ['the', 'this', 'these', 'those', 'it', 'there']
            first_word = sentence.split()[0].lower() if sentence.split() else ''
            if first_word in formal_starters:
                score += 10
            
            # Check for lack of contractions (AI often avoids them)
            contractions = ["n't", "'re", "'ve", "'ll", "'m", "'d"]
            has_contraction = any(c in sentence_lower for c in contractions)
            if not has_contraction and word_count > 10:
                score += 10
            
            # Check for passive voice indicators
            passive_patterns = [' is ', ' are ', ' was ', ' were ', ' been ', ' being ']
            passive_count = sum(1 for p in passive_patterns if p in sentence_lower)
            if passive_count >= 2:
                score += 15
            
            # Normalize score
            ai_score = min(100, score)
            
            # Classify
            if ai_score >= 50:
                classification = 'likely_ai'
            elif ai_score >= 30:
                classification = 'possibly_ai'
            else:
                classification = 'likely_human'
            
            sentences_analysis.append({
                'text': sentence,
                'start': match.start(),
                'end': match.end(),
                'ai_score': ai_score,
                'classification': classification
            })
        
        return sentences_analysis
    
    def get_highlighted_analysis(self, text):
        """
        Get complete analysis with sentence-level AI detection and grammar errors.
        Returns data structured for highlighted PDF generation.
        """
        # Get sentence-level AI analysis
        sentences = self.analyze_sentences_for_ai(text)
        
        # Get grammar errors with positions
        grammar_result = self.check_grammar(text)
        
        # Get overall AI detection
        overall_ai = self.detect_ai_generated(text)
        
        return {
            'sentences': sentences,
            'grammar_errors': grammar_result.get('errors', []),
            'overall_ai': overall_ai,
            'full_text': text
        }
    
    def analyze_page(self, page_text, page_number):
        """
        Analyze a single page comprehensively.
        Returns detailed analysis with AI detection, grammar, and corrections.
        """
        if not page_text or len(page_text.strip()) < 20:
            return {
                'page_number': page_number,
                'word_count': len(page_text.split()) if page_text else 0,
                'issues': [],
                'ai_score': 0,
                'grammar_score': 100,
                'quality_score': 100,
                'sentences_analysis': [],
                'ai_sentences_count': 0,
                'grammar_errors_count': 0,
                'corrections': [],
                'suggestions': [],
                'text': page_text or ''
            }
        
        # Analyze sentences for AI
        sentences_analysis = self.analyze_sentences_for_ai(page_text)
        
        # Get grammar errors
        grammar_result = self.check_grammar(page_text)
        
        # Get overall AI detection for page
        ai_result = self.detect_ai_generated(page_text)
        
        # Calculate page scores
        ai_probability = ai_result.get('ai_probability', 0)
        originality_score = 100 - ai_probability
        
        word_count = max(len(page_text.split()), 1)
        error_count = grammar_result.get('error_count', 0)
        errors_per_100 = (error_count / word_count) * 100
        grammar_score = max(0, 100 - (errors_per_100 * 10))
        
        # Build corrections and issues list
        issues = []
        corrections = []
        
        # Process grammar errors with corrections
        for error in grammar_result.get('errors', []):
            offset = error.get('offset', 0)
            length = error.get('length', 1)
            
            # Get the problematic text
            original_text = page_text[offset:offset + length] if offset + length <= len(page_text) else ''
            
            # Get context
            context_start = max(0, offset - 40)
            context_end = min(len(page_text), offset + length + 40)
            context = page_text[context_start:context_end]
            
            issue = {
                'type': 'grammar',
                'severity': 'medium',
                'message': error.get('message', 'Grammar issue'),
                'original': original_text,
                'context': context,
                'offset': offset,
                'length': length,
                'category': error.get('category', 'GRAMMAR')
            }
            issues.append(issue)
            
            # Add correction
            replacements = error.get('replacements', [])
            if replacements:
                corrections.append({
                    'type': 'grammar',
                    'original': original_text,
                    'correction': replacements[0],
                    'alternatives': replacements[1:3] if len(replacements) > 1 else [],
                    'explanation': error.get('message', ''),
                    'context': context
                })
        
        # Process AI-detected sentences
        ai_sentences = []
        for sent in sentences_analysis:
            if sent.get('classification') in ['likely_ai', 'possibly_ai']:
                ai_sentences.append(sent)
                issue = {
                    'type': 'ai_generated',
                    'severity': 'high' if sent['classification'] == 'likely_ai' else 'medium',
                    'message': f"Sentence appears to be AI-generated (Score: {sent['ai_score']}%)",
                    'original': sent['text'],
                    'context': sent['text'],
                    'ai_score': sent['ai_score'],
                    'classification': sent['classification']
                }
                issues.append(issue)
        
        # Generate suggestions for improvement
        suggestions = self._generate_improvement_suggestions(
            ai_result, grammar_result, sentences_analysis, ai_sentences
        )
        
        # Calculate overall page quality
        quality_score = int(originality_score * 0.5 + grammar_score * 0.5)
        
        return {
            'page_number': page_number,
            'word_count': word_count,
            'issues': issues,
            'ai_score': ai_probability,
            'grammar_score': int(grammar_score),
            'quality_score': quality_score,
            'sentences_analysis': sentences_analysis,
            'ai_sentences_count': len(ai_sentences),
            'grammar_errors_count': error_count,
            'corrections': corrections,
            'suggestions': suggestions,
            'text': page_text
        }
    
    def _generate_improvement_suggestions(self, ai_result, grammar_result, sentences, ai_sentences):
        """Generate specific suggestions to improve document quality."""
        suggestions = []
        
        # AI-related suggestions
        ai_prob = ai_result.get('ai_probability', 0)
        if ai_prob > 60:
            suggestions.append({
                'category': 'Originality',
                'priority': 'high',
                'suggestion': 'High AI probability detected. Consider rewriting in your own words.',
                'tips': [
                    'Use personal anecdotes or experiences',
                    'Vary your sentence structure',
                    'Add contractions and informal language where appropriate',
                    'Include your unique perspective and analysis',
                    'Use more varied vocabulary'
                ]
            })
        elif ai_prob > 30:
            suggestions.append({
                'category': 'Originality',
                'priority': 'medium',
                'suggestion': 'Some sentences may appear AI-generated. Review highlighted sections.',
                'tips': [
                    'Vary sentence starters',
                    'Add more personal voice',
                    'Use contractions naturally'
                ]
            })
        
        # Grammar-related suggestions
        error_count = grammar_result.get('error_count', 0)
        if error_count > 10:
            suggestions.append({
                'category': 'Grammar',
                'priority': 'high',
                'suggestion': f'{error_count} grammar errors found. Careful proofreading needed.',
                'tips': [
                    'Use spell-check tools',
                    'Read aloud to catch awkward phrasing',
                    'Check subject-verb agreement',
                    'Verify punctuation usage'
                ]
            })
        elif error_count > 0:
            suggestions.append({
                'category': 'Grammar',
                'priority': 'medium',
                'suggestion': f'{error_count} minor grammar issues found.',
                'tips': [
                    'Review the corrections provided',
                    'Double-check punctuation'
                ]
            })
        
        # Sentence structure suggestions
        features = ai_result.get('features', {})
        sentence_variance = features.get('sentence_length_variance', 10)
        if sentence_variance < 5:
            suggestions.append({
                'category': 'Writing Style',
                'priority': 'medium',
                'suggestion': 'Sentence lengths are too uniform. Vary your sentence structure.',
                'tips': [
                    'Mix short and long sentences',
                    'Use compound and complex sentences',
                    'Break up long paragraphs'
                ]
            })
        
        vocab_richness = features.get('vocabulary_richness', 0.5)
        if vocab_richness < 0.35:
            suggestions.append({
                'category': 'Vocabulary',
                'priority': 'medium',
                'suggestion': 'Limited vocabulary diversity. Use more varied word choices.',
                'tips': [
                    'Use a thesaurus for common words',
                    'Avoid repeating the same words',
                    'Use specific rather than generic terms'
                ]
            })
        
        # If quality is already good
        if not suggestions:
            suggestions.append({
                'category': 'Overall',
                'priority': 'low',
                'suggestion': 'Document quality is good!',
                'tips': [
                    'Continue maintaining this writing quality',
                    'Minor improvements can still be made by reviewing highlighted sections'
                ]
            })
        
        return suggestions
    
    def analyze_document_by_pages(self, pages_content):
        """
        Analyze entire document page by page.
        Returns comprehensive analysis with per-page breakdown.
        """
        pages_analysis = []
        total_issues = 0
        total_ai_sentences = 0
        total_grammar_errors = 0
        worst_pages = []
        
        for page in pages_content:
            page_analysis = self.analyze_page(page['text'], page['page_number'])
            pages_analysis.append(page_analysis)
            
            total_issues += len(page_analysis['issues'])
            total_ai_sentences += page_analysis['ai_sentences_count']
            total_grammar_errors += page_analysis['grammar_errors_count']
            
            # Track problem pages
            if page_analysis['quality_score'] < 80:
                worst_pages.append({
                    'page': page['page_number'],
                    'quality_score': page_analysis['quality_score'],
                    'ai_score': page_analysis['ai_score'],
                    'grammar_errors': page_analysis['grammar_errors_count']
                })
        
        # Sort worst pages by quality score
        worst_pages.sort(key=lambda x: x['quality_score'])
        
        # Calculate overall document scores
        if pages_analysis:
            avg_ai_score = sum(p['ai_score'] for p in pages_analysis) / len(pages_analysis)
            avg_grammar_score = sum(p['grammar_score'] for p in pages_analysis) / len(pages_analysis)
            avg_quality_score = sum(p['quality_score'] for p in pages_analysis) / len(pages_analysis)
        else:
            avg_ai_score = 0
            avg_grammar_score = 100
            avg_quality_score = 100
        
        # Generate overall suggestions
        full_text = '\n\n'.join([p['text'] for p in pages_content])
        overall_ai = self.detect_ai_generated(full_text) if full_text else {}
        overall_grammar = self.check_grammar(full_text) if full_text else {'error_count': 0, 'errors': []}
        
        overall_suggestions = self._generate_improvement_suggestions(
            overall_ai, overall_grammar, [], []
        )
        
        return {
            'pages_analysis': pages_analysis,
            'total_pages': len(pages_analysis),
            'total_issues': total_issues,
            'total_ai_sentences': total_ai_sentences,
            'total_grammar_errors': total_grammar_errors,
            'worst_pages': worst_pages[:5],  # Top 5 worst pages
            'average_scores': {
                'ai_probability': int(avg_ai_score),
                'originality': int(100 - avg_ai_score),
                'grammar': int(avg_grammar_score),
                'quality': int(avg_quality_score)
            },
            'overall_suggestions': overall_suggestions
        }