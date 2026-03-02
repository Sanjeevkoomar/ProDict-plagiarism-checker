from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from rest_framework import status
from django.http import HttpResponse
from .serializers import TextAnalysisSerializer
from .plagiarism_detector import PlagiarismDetector
from .file_parser import FileParser
from .pdf_generator import PDFReportGenerator

# Initialize detector (singleton pattern)
detector = PlagiarismDetector()
file_parser = FileParser()
pdf_generator = PDFReportGenerator()

@api_view(['POST'])
def analyze_texts(request):
    """
    Analyze texts for plagiarism, AI generation, and grammar
    """
    serializer = TextAnalysisSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    texts = serializer.validated_data['texts']
    threshold = serializer.validated_data['threshold']
    check_grammar = serializer.validated_data['check_grammar']
    check_ai = serializer.validated_data['check_ai']
    
    results = {
        'plagiarism': detector.detect_plagiarism(texts, threshold),
        'ai_detection': [],
        'grammar_check': []
    }
    
    # Individual text analysis
    for i, text in enumerate(texts):
        if check_ai:
            ai_result = detector.detect_ai_generated(text)
            results['ai_detection'].append({
                'text_index': i,
                **ai_result
            })
        
        if check_grammar:
            grammar_result = detector.check_grammar(text)
            results['grammar_check'].append({
                'text_index': i,
                **grammar_result
            })
    
    return Response(results, status=status.HTTP_200_OK)

@api_view(['GET'])
def get_models(request):
    """Get available analysis models"""
    models = {
        'embedding_models': [
            {'name': 'Sentence Transformers (all-MiniLM-L6-v2)', 'type': 'free'},
        ],
        'analysis_types': ['plagiarism', 'ai_detection', 'grammar_check']
    }
    return Response(models)


@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser])
def analyze_file(request):
    """
    Analyze uploaded file for AI-generated text and grammar
    Returns analysis results with score (0-100%)
    """
    if 'file' not in request.FILES:
        return Response(
            {'error': 'No file uploaded'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    uploaded_file = request.FILES['file']
    filename = uploaded_file.name
    
    # Check if file type is supported
    if not file_parser.is_supported(filename):
        return Response(
            {'error': f'Unsupported file type. Supported: {", ".join(FileParser.SUPPORTED_EXTENSIONS)}'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        # Parse file and extract text
        parsed_data = file_parser.parse_file(uploaded_file, filename)
        text = parsed_data['text']
        
        if not text.strip():
            return Response(
                {'error': 'No text content found in the file'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Perform AI detection
        ai_result = detector.detect_ai_generated(text)
        
        # Perform grammar check
        grammar_result = detector.check_grammar(text)
        
        # Calculate individual scores
        ai_probability = ai_result.get('ai_probability', 0)
        
        # Originality score: inverse of AI probability
        # If AI prob is 20%, originality is 80%
        originality_score = 100 - ai_probability
        
        # Grammar score: based on errors per 100 words
        # Typical acceptable rate: < 2 errors per 100 words
        word_count = max(parsed_data['word_count'], 1)
        error_count = grammar_result.get('error_count', 0)
        errors_per_100 = (error_count / word_count) * 100
        
        # Grammar score: 100 if no errors, decreases with more errors
        # 5 errors per 100 words = 50% score, 10+ errors = 0%
        grammar_score = max(0, 100 - (errors_per_100 * 10))
        
        # Quality score based on writing features
        features = ai_result.get('features', {})
        vocab_richness = features.get('vocabulary_richness', 0.5)
        sentence_variance = features.get('sentence_length_variance', 8)
        hapax_ratio = features.get('hapax_ratio', 0.5)
        
        # Writing quality: based on vocabulary diversity and sentence variety
        # Good vocabulary richness: 0.4-0.7, good hapax ratio: 0.4-0.6
        vocab_quality = min(vocab_richness / 0.6, 1.0) * 100
        variety_quality = min(sentence_variance / 10, 1.0) * 100
        
        # Calculate overall quality score
        # Weighted average: Originality (50%), Grammar (25%), Writing Quality (25%)
        writing_quality = (vocab_quality + variety_quality) / 2
        overall_score = int(
            originality_score * 0.50 +
            grammar_score * 0.25 +
            writing_quality * 0.25
        )
        overall_score = max(0, min(100, overall_score))
        
        results = {
            'filename': filename,
            'file_info': {
                'pages': parsed_data['pages'],
                'word_count': parsed_data['word_count'],
                'char_count': parsed_data['char_count']
            },
            'ai_detection': ai_result,
            'grammar_check': grammar_result,
            'overall_score': overall_score,
            'text_preview': text[:500] + ('...' if len(text) > 500 else ''),
            'analysis_breakdown': {
                'originality_score': int(originality_score),
                'grammar_score': int(grammar_score),
                'writing_quality': int(writing_quality)
            }
        }
        
        return Response(results, status=status.HTTP_200_OK)
        
    except ValueError as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response(
            {'error': f'Analysis failed: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser])
def generate_report(request):
    """
    Generate PDF report from file analysis with highlighted text
    showing AI-generated sections and grammar errors with colors.
    """
    if 'file' not in request.FILES:
        return Response(
            {'error': 'No file uploaded'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    uploaded_file = request.FILES['file']
    filename = uploaded_file.name
    
    # Check if file type is supported
    if not file_parser.is_supported(filename):
        return Response(
            {'error': f'Unsupported file type. Supported: {", ".join(FileParser.SUPPORTED_EXTENSIONS)}'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        # Parse file and extract text
        parsed_data = file_parser.parse_file(uploaded_file, filename)
        text = parsed_data['text']
        
        if not text.strip():
            return Response(
                {'error': 'No text content found in the file'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get highlighted analysis (sentence-level AI detection + grammar)
        highlighted_data = detector.get_highlighted_analysis(text)
        
        # Perform overall analysis
        ai_result = highlighted_data['overall_ai']
        grammar_result = {
            'error_count': len(highlighted_data['grammar_errors']),
            'errors': highlighted_data['grammar_errors']
        }
        
        # Calculate individual scores
        ai_probability = ai_result.get('ai_probability', 0)
        originality_score = 100 - ai_probability
        
        word_count = max(parsed_data['word_count'], 1)
        error_count = grammar_result.get('error_count', 0)
        errors_per_100 = (error_count / word_count) * 100
        grammar_score = max(0, 100 - (errors_per_100 * 10))
        
        features = ai_result.get('features', {})
        vocab_richness = features.get('vocabulary_richness', 0.5)
        sentence_variance = features.get('sentence_length_variance', 8)
        
        vocab_quality = min(vocab_richness / 0.6, 1.0) * 100
        variety_quality = min(sentence_variance / 10, 1.0) * 100
        writing_quality = (vocab_quality + variety_quality) / 2
        
        overall_score = int(
            originality_score * 0.50 +
            grammar_score * 0.25 +
            writing_quality * 0.25
        )
        overall_score = max(0, min(100, overall_score))
        
        # Prepare analysis results for PDF
        analysis_results = {
            'filename': filename,
            'overall_score': overall_score,
            'ai_detection': ai_result,
            'grammar_check': grammar_result,
            'text_preview': text[:2000],
            'analysis_breakdown': {
                'originality_score': int(originality_score),
                'grammar_score': int(grammar_score),
                'writing_quality': int(writing_quality)
            },
            'file_info': {
                'word_count': parsed_data['word_count'],
                'char_count': parsed_data['char_count'],
                'pages': parsed_data['pages']
            }
        }
        
        # Generate highlighted PDF report
        pdf_buffer = pdf_generator.generate_highlighted_report(analysis_results, highlighted_data)
        
        # Create HTTP response with PDF
        response = HttpResponse(pdf_buffer.read(), content_type='application/pdf')
        report_filename = f"analysis_report_{filename.rsplit('.', 1)[0]}.pdf"
        response['Content-Disposition'] = f'attachment; filename="{report_filename}"'
        
        return response
        
    except ValueError as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response(
            {'error': f'Report generation failed: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser])
def generate_detailed_report(request):
    """
    Generate detailed page-by-page PDF report with:
    - Per-page AI detection, grammar, and quality scores
    - Highlighted problematic sentences with colors
    - Corrections for each mistake
    - Suggestions to reach 100% quality
    - Which pages and sentences reduce the score
    """
    if 'file' not in request.FILES:
        return Response(
            {'error': 'No file uploaded'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    uploaded_file = request.FILES['file']
    filename = uploaded_file.name
    
    # Check if file type is supported
    if not file_parser.is_supported(filename):
        return Response(
            {'error': f'Unsupported file type. Supported: {", ".join(FileParser.SUPPORTED_EXTENSIONS)}'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        # Parse file page by page
        parsed_data = file_parser.parse_file_by_pages(uploaded_file, filename)
        
        if not parsed_data['pages_content']:
            return Response(
                {'error': 'No content found in the file'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Analyze document page by page
        document_analysis = detector.analyze_document_by_pages(parsed_data['pages_content'])
        
        # Generate detailed PDF report
        pdf_buffer = pdf_generator.generate_detailed_report(document_analysis, filename)
        
        # Create HTTP response with PDF
        response = HttpResponse(pdf_buffer.read(), content_type='application/pdf')
        report_filename = f"detailed_report_{filename.rsplit('.', 1)[0]}.pdf"
        response['Content-Disposition'] = f'attachment; filename="{report_filename}"'
        
        return response
        
    except ValueError as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        import traceback
        traceback.print_exc()
        return Response(
            {'error': f'Detailed report generation failed: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser])
def analyze_file_detailed(request):
    """
    Analyze uploaded file page by page and return JSON with detailed analysis.
    Includes per-page breakdown, problematic sentences, and corrections.
    """
    if 'file' not in request.FILES:
        return Response(
            {'error': 'No file uploaded'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    uploaded_file = request.FILES['file']
    filename = uploaded_file.name
    
    if not file_parser.is_supported(filename):
        return Response(
            {'error': f'Unsupported file type. Supported: {", ".join(FileParser.SUPPORTED_EXTENSIONS)}'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        # Parse file page by page
        parsed_data = file_parser.parse_file_by_pages(uploaded_file, filename)
        
        if not parsed_data['pages_content']:
            return Response(
                {'error': 'No content found in the file'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Analyze document page by page
        document_analysis = detector.analyze_document_by_pages(parsed_data['pages_content'])
        
        # Prepare response with page analysis
        pages_summary = []
        for page in document_analysis['pages_analysis']:
            # Limit issues and corrections for JSON response
            pages_summary.append({
                'page_number': page['page_number'],
                'word_count': page['word_count'],
                'quality_score': page['quality_score'],
                'ai_score': page['ai_score'],
                'grammar_score': page['grammar_score'],
                'ai_sentences_count': page['ai_sentences_count'],
                'grammar_errors_count': page['grammar_errors_count'],
                'issues': page['issues'][:15],  # Limit to top 15 issues
                'corrections': page['corrections'][:10],  # Limit to top 10 corrections
                'suggestions': page['suggestions']
            })
        
        response_data = {
            'filename': filename,
            'total_pages': document_analysis['total_pages'],
            'total_issues': document_analysis['total_issues'],
            'total_ai_sentences': document_analysis['total_ai_sentences'],
            'total_grammar_errors': document_analysis['total_grammar_errors'],
            'average_scores': document_analysis['average_scores'],
            'worst_pages': document_analysis['worst_pages'],
            'overall_suggestions': document_analysis['overall_suggestions'],
            'pages_analysis': pages_summary,
            'file_info': {
                'word_count': parsed_data['word_count'],
                'char_count': parsed_data['char_count']
            }
        }
        
        return Response(response_data, status=status.HTTP_200_OK)
        
    except ValueError as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response(
            {'error': f'Detailed analysis failed: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


# ============================================
# Authentication Views
# ============================================
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth.models import User
from .serializers import (
    UserRegistrationSerializer, 
    UserSerializer, 
    ChangePasswordSerializer,
    WebCrawlSerializer,
    URLCompareSerializer,
    AIDetectionSerializer
)


class RegisterView(APIView):
    """User registration endpoint"""
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            refresh = RefreshToken.for_user(user)
            return Response({
                'message': 'User registered successfully',
                'user': UserSerializer(user).data,
                'tokens': {
                    'refresh': str(refresh),
                    'access': str(refresh.access_token),
                }
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ProfileView(APIView):
    """Get and update user profile"""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)
    
    def put(self, request):
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ChangePasswordView(APIView):
    """Change user password"""
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        if serializer.is_valid():
            if not request.user.check_password(serializer.validated_data['old_password']):
                return Response(
                    {'old_password': 'Wrong password'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            request.user.set_password(serializer.validated_data['new_password'])
            request.user.save()
            return Response({'message': 'Password changed successfully'})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LogoutView(APIView):
    """Blacklist refresh token on logout"""
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        try:
            refresh_token = request.data.get('refresh')
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
                return Response({'message': 'Logged out successfully'})
            return Response(
                {'error': 'Refresh token required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )


# ============================================
# Web Crawler Views
# ============================================
from .web_crawler import WebPlagiarismChecker

web_checker = None

def get_web_checker():
    """Lazy load web plagiarism checker"""
    global web_checker
    if web_checker is None:
        web_checker = WebPlagiarismChecker()
    return web_checker


@api_view(['POST'])
def crawl_and_check(request):
    """
    Crawl a website and check for plagiarism
    """
    serializer = WebCrawlSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    url = serializer.validated_data['url']
    text = serializer.validated_data['text']
    threshold = serializer.validated_data['threshold']
    stay_on_domain = serializer.validated_data['stay_on_domain']
    
    try:
        checker = get_web_checker()
        results = checker.check_plagiarism(
            text, 
            [url], 
            crawl=True, 
            stay_on_domain=stay_on_domain
        )
        
        # Filter results by threshold
        matches = [r for r in results['matches'] if r['similarity'] >= threshold]
        
        return Response({
            'original_text': text[:200] + '...' if len(text) > 200 else text,
            'urls_checked': results['total_urls_checked'],
            'match_count': len(matches),
            'matches': matches,
            'highest_similarity': max([m['similarity'] for m in matches], default=0),
            'threshold': threshold
        })
    except Exception as e:
        return Response(
            {'error': f'Web crawl failed: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
def compare_urls(request):
    """
    Compare text against specific URLs
    """
    serializer = URLCompareSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    urls = serializer.validated_data['urls']
    text = serializer.validated_data['text']
    threshold = serializer.validated_data['threshold']
    
    try:
        checker = get_web_checker()
        results = checker.check_plagiarism(text, urls, crawl=False)
        
        matches = [r for r in results['matches'] if r['similarity'] >= threshold]
        
        return Response({
            'original_text': text[:200] + '...' if len(text) > 200 else text,
            'urls_checked': len(urls),
            'match_count': len(matches),
            'matches': matches,
            'threshold': threshold
        })
    except Exception as e:
        return Response(
            {'error': f'URL comparison failed: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


# ============================================
# AI Detection Service Views
# ============================================
from .ai_detection_service import CombinedAIDetector

ai_detector = None

def get_ai_detector():
    """Lazy load AI detector"""
    global ai_detector
    if ai_detector is None:
        ai_detector = CombinedAIDetector()
    return ai_detector


@api_view(['POST'])
def detect_ai_advanced(request):
    """
    Detect AI-generated text using multiple services
    """
    serializer = AIDetectionSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    text = serializer.validated_data['text']
    services = serializer.validated_data.get('services', ['local'])
    use_all = serializer.validated_data.get('use_all_available', False)
    
    try:
        combined_detector = get_ai_detector()
        
        if use_all:
            results = combined_detector.detect_all(text)
        else:
            results = combined_detector.detect_with_services(text, services)
        
        return Response(results)
    except Exception as e:
        return Response(
            {'error': f'AI detection failed: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
def get_ai_services(request):
    """
    Get available AI detection services and their status
    """
    try:
        combined_detector = get_ai_detector()
        available = combined_detector.get_available_services()
        
        return Response({
            'available_services': available,
            'service_details': {
                'gptzero': {
                    'name': 'GPTZero',
                    'configured': 'gptzero' in available,
                    'description': 'Specialized AI content detection'
                },
                'deepseek': {
                    'name': 'DeepSeek',
                    'configured': 'deepseek' in available,
                    'description': 'DeepSeek AI detection service'
                },
                'openai': {
                    'name': 'OpenAI',
                    'configured': 'openai' in available,
                    'description': 'OpenAI text classification'
                },
                'local': {
                    'name': 'Local Analysis',
                    'configured': True,
                    'description': 'Built-in linguistic analysis'
                }
            }
        })
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )