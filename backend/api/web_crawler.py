import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import re
import time
from typing import List, Dict, Set
import hashlib


class WebCrawler:
    """
    Web crawler for indexing web content to compare against uploaded documents.
    Useful for detecting plagiarism from online sources.
    """
    
    def __init__(self, max_pages: int = 10, max_depth: int = 2, timeout: int = 10):
        self.max_pages = max_pages
        self.max_depth = max_depth
        self.timeout = timeout
        self.visited_urls: Set[str] = set()
        self.indexed_content: List[Dict] = []
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
    
    def _normalize_url(self, url: str) -> str:
        """Normalize URL for consistent comparison"""
        parsed = urlparse(url)
        # Remove fragment and trailing slash
        normalized = f"{parsed.scheme}://{parsed.netloc}{parsed.path.rstrip('/')}"
        if parsed.query:
            normalized += f"?{parsed.query}"
        return normalized
    
    def _is_valid_url(self, url: str, base_domain: str = None) -> bool:
        """Check if URL is valid and should be crawled"""
        try:
            parsed = urlparse(url)
            if parsed.scheme not in ['http', 'https']:
                return False
            
            # Skip common non-content URLs
            skip_patterns = [
                r'\.(jpg|jpeg|png|gif|svg|ico|css|js|pdf|zip|exe|mp3|mp4|avi)$',
                r'(login|logout|signin|signup|register|cart|checkout)',
                r'(facebook|twitter|instagram|linkedin|youtube)\.com',
            ]
            for pattern in skip_patterns:
                if re.search(pattern, url, re.IGNORECASE):
                    return False
            
            # Optionally restrict to same domain
            if base_domain and parsed.netloc != base_domain:
                return False
            
            return True
        except Exception:
            return False
    
    def _extract_text(self, soup: BeautifulSoup) -> str:
        """Extract readable text from HTML"""
        # Remove script and style elements
        for script in soup(["script", "style", "nav", "footer", "header", "aside"]):
            script.decompose()
        
        # Get text
        text = soup.get_text(separator=' ')
        
        # Clean up whitespace
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = ' '.join(chunk for chunk in chunks if chunk)
        
        return text
    
    def _extract_links(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        """Extract all valid links from the page"""
        links = []
        for a_tag in soup.find_all('a', href=True):
            href = a_tag['href']
            full_url = urljoin(base_url, href)
            normalized = self._normalize_url(full_url)
            if normalized not in self.visited_urls:
                links.append(normalized)
        return links
    
    def _get_content_hash(self, text: str) -> str:
        """Generate hash for content deduplication"""
        return hashlib.md5(text.encode()).hexdigest()
    
    def crawl_url(self, start_url: str, stay_on_domain: bool = True) -> List[Dict]:
        """
        Crawl a URL and its linked pages to index content.
        
        Args:
            start_url: The starting URL to crawl
            stay_on_domain: If True, only crawl pages on the same domain
            
        Returns:
            List of indexed page content
        """
        self.visited_urls.clear()
        self.indexed_content.clear()
        
        parsed_start = urlparse(start_url)
        base_domain = parsed_start.netloc if stay_on_domain else None
        
        # BFS crawling
        queue = [(start_url, 0)]  # (url, depth)
        content_hashes = set()
        
        while queue and len(self.indexed_content) < self.max_pages:
            url, depth = queue.pop(0)
            
            if url in self.visited_urls or depth > self.max_depth:
                continue
            
            if not self._is_valid_url(url, base_domain):
                continue
            
            self.visited_urls.add(url)
            
            try:
                response = requests.get(
                    url, 
                    headers=self.headers, 
                    timeout=self.timeout,
                    allow_redirects=True
                )
                response.raise_for_status()
                
                # Only process HTML content
                content_type = response.headers.get('content-type', '')
                if 'text/html' not in content_type:
                    continue
                
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Extract text content
                text = self._extract_text(soup)
                
                # Skip if too short or duplicate
                if len(text) < 200:
                    continue
                
                content_hash = self._get_content_hash(text[:1000])
                if content_hash in content_hashes:
                    continue
                content_hashes.add(content_hash)
                
                # Get title
                title = soup.title.string if soup.title else url
                
                # Index the content
                self.indexed_content.append({
                    'url': url,
                    'title': title,
                    'text': text,
                    'word_count': len(text.split()),
                    'crawled_at': time.strftime('%Y-%m-%d %H:%M:%S')
                })
                
                # Extract and queue links
                if depth < self.max_depth:
                    links = self._extract_links(soup, url)
                    for link in links:
                        if link not in self.visited_urls:
                            queue.append((link, depth + 1))
                
                # Be polite - add delay between requests
                time.sleep(0.5)
                
            except requests.RequestException as e:
                print(f"Error crawling {url}: {e}")
                continue
            except Exception as e:
                print(f"Unexpected error crawling {url}: {e}")
                continue
        
        return self.indexed_content
    
    def search_url(self, url: str) -> Dict:
        """
        Fetch and index a single URL without following links.
        
        Args:
            url: The URL to fetch
            
        Returns:
            Dictionary with page content
        """
        try:
            response = requests.get(
                url, 
                headers=self.headers, 
                timeout=self.timeout,
                allow_redirects=True
            )
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            text = self._extract_text(soup)
            title = soup.title.string if soup.title else url
            
            return {
                'url': url,
                'title': title,
                'text': text,
                'word_count': len(text.split()),
                'success': True
            }
            
        except Exception as e:
            return {
                'url': url,
                'error': str(e),
                'success': False
            }
    
    def search_google(self, query: str, num_results: int = 5) -> List[Dict]:
        """
        Search Google and return top results.
        Note: For production use, consider using Google Custom Search API.
        
        Args:
            query: Search query
            num_results: Number of results to return
            
        Returns:
            List of search results with URLs
        """
        # This is a simplified version - for production, use Google Custom Search API
        search_url = f"https://www.google.com/search?q={query}&num={num_results}"
        
        try:
            response = requests.get(search_url, headers=self.headers, timeout=self.timeout)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            results = []
            for g in soup.find_all('div', class_='g'):
                anchor = g.find('a')
                if anchor and anchor.get('href'):
                    href = anchor['href']
                    if href.startswith('http'):
                        title = anchor.get_text()
                        results.append({
                            'url': href,
                            'title': title
                        })
                        if len(results) >= num_results:
                            break
            
            return results
            
        except Exception as e:
            return [{'error': str(e)}]


class WebPlagiarismChecker:
    """
    Check document text against web sources for plagiarism.
    """
    
    def __init__(self, detector):
        """
        Args:
            detector: PlagiarismDetector instance for similarity comparison
        """
        self.crawler = WebCrawler(max_pages=5, max_depth=1)
        self.detector = detector
    
    def check_against_url(self, text: str, url: str, threshold: float = 0.7) -> Dict:
        """
        Check text against a specific URL for plagiarism.
        
        Args:
            text: Document text to check
            url: URL to compare against
            threshold: Similarity threshold (0-1)
            
        Returns:
            Comparison results
        """
        web_content = self.crawler.search_url(url)
        
        if not web_content.get('success'):
            return {
                'url': url,
                'error': web_content.get('error', 'Failed to fetch URL'),
                'similarity': 0
            }
        
        # Compare using plagiarism detector
        texts = [text, web_content['text']]
        result = self.detector.detect_plagiarism(texts, threshold)
        
        similarity = 0
        if result.get('similarity_matrix'):
            similarity = result['similarity_matrix'][0][1]
        
        return {
            'url': url,
            'title': web_content.get('title', url),
            'similarity': round(similarity * 100, 2),
            'is_match': similarity >= threshold,
            'web_word_count': web_content.get('word_count', 0)
        }
    
    def check_against_urls(self, text: str, urls: List[str], threshold: float = 0.7) -> Dict:
        """
        Check text against multiple URLs.
        
        Args:
            text: Document text to check
            urls: List of URLs to compare against
            threshold: Similarity threshold (0-1)
            
        Returns:
            Aggregated comparison results
        """
        results = []
        highest_similarity = 0
        
        for url in urls:
            result = self.check_against_url(text, url, threshold)
            results.append(result)
            if result.get('similarity', 0) > highest_similarity:
                highest_similarity = result['similarity']
        
        # Sort by similarity (highest first)
        results.sort(key=lambda x: x.get('similarity', 0), reverse=True)
        
        return {
            'total_urls_checked': len(urls),
            'highest_similarity': highest_similarity,
            'matches_found': sum(1 for r in results if r.get('is_match', False)),
            'results': results
        }
    
    def crawl_and_check(self, text: str, start_url: str, threshold: float = 0.7) -> Dict:
        """
        Crawl a website and check document against all crawled pages.
        
        Args:
            text: Document text to check
            start_url: Starting URL to crawl
            threshold: Similarity threshold (0-1)
            
        Returns:
            Crawl and comparison results
        """
        # Crawl the website
        crawled_pages = self.crawler.crawl_url(start_url)
        
        if not crawled_pages:
            return {
                'error': 'Failed to crawl any pages',
                'pages_crawled': 0
            }
        
        results = []
        highest_similarity = 0
        
        for page in crawled_pages:
            # Compare each page
            texts = [text, page['text']]
            plagiarism_result = self.detector.detect_plagiarism(texts, threshold)
            
            similarity = 0
            if plagiarism_result.get('similarity_matrix'):
                similarity = plagiarism_result['similarity_matrix'][0][1]
            
            result = {
                'url': page['url'],
                'title': page['title'],
                'similarity': round(similarity * 100, 2),
                'is_match': similarity >= threshold
            }
            results.append(result)
            
            if similarity > highest_similarity:
                highest_similarity = similarity
        
        # Sort by similarity
        results.sort(key=lambda x: x['similarity'], reverse=True)
        
        return {
            'pages_crawled': len(crawled_pages),
            'highest_similarity': round(highest_similarity * 100, 2),
            'matches_found': sum(1 for r in results if r['is_match']),
            'results': results[:10]  # Return top 10
        }
