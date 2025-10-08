from flask import Flask, render_template, request, jsonify
import re
import nltk
import os
import ssl
from collections import Counter

# Fix SSL certificate issues for NLTK download
try:
    _create_unverified_https_context = ssl._create_unverified_context
except AttributeError:
    pass
else:
    ssl._create_default_https_context = _create_unverified_https_context

# Download required NLTK data with error handling
def download_nltk_data():
    required_data = ['punkt', 'punkt_tab', 'stopwords']
    for data in required_data:
        try:
            nltk.data.find(f'tokenizers/{data}' if data != 'stopwords' else f'corpora/{data}')
            print(f"NLTK {data} already downloaded")
        except LookupError:
            print(f"Downloading NLTK {data} data...")
            nltk.download(data, quiet=True)

# Download data on startup
download_nltk_data()

local_summarizer = Flask(__name__)

class EnhancedSummarizer:
    def __init__(self):
        self.available = True
        self.stop_words = set(nltk.corpus.stopwords.words('english'))
    
    def summarize(self, text, num_sentences=5):
        """Enhanced extractive summarization using TF-IDF like scoring"""
        try:
            # Tokenize into sentences
            sentences = nltk.sent_tokenize(text)
            
            if len(sentences) <= num_sentences:
                return sentences
            
            # Remove very short sentences
            sentences = [s.strip() for s in sentences if len(s.strip()) > 20]
            
            # Calculate word frequencies (excluding stop words)
            word_frequencies = {}
            total_words = 0
            
            for sentence in sentences:
                words = nltk.word_tokenize(sentence.lower())
                for word in words:
                    if word.isalpha() and word not in self.stop_words:
                        if word not in word_frequencies:
                            word_frequencies[word] = 1
                        else:
                            word_frequencies[word] += 1
                        total_words += 1
            
            # Normalize word frequencies
            if total_words > 0:
                for word in word_frequencies:
                    word_frequencies[word] = word_frequencies[word] / total_words
            
            # Calculate sentence scores
            sentence_scores = {}
            for i, sentence in enumerate(sentences):
                words = nltk.word_tokenize(sentence.lower())
                sentence_score = 0
                significant_words = 0
                
                for word in words:
                    if word.isalpha() and word not in self.stop_words:
                        sentence_score += word_frequencies.get(word, 0)
                        significant_words += 1
                
                # Average score per significant word
                if significant_words > 0:
                    sentence_score = sentence_score / significant_words
                
                # Boost scores for sentences at beginning and end
                if i < 2:  # First two sentences
                    sentence_score *= 1.5
                elif i > len(sentences) - 3:  # Last three sentences
                    sentence_score *= 1.3
                
                sentence_scores[i] = sentence_score
            
            # Get top sentences
            ranked_sentences = sorted(sentence_scores.items(), key=lambda x: x[1], reverse=True)
            top_sentence_indices = [idx for idx, score in ranked_sentences[:num_sentences]]
            top_sentence_indices.sort()  # Maintain original order
            
            summary_sentences = [sentences[i] for i in top_sentence_indices]
            return summary_sentences
            
        except Exception as e:
            print(f"Error in summarization: {e}")
            # Fallback: return first few meaningful sentences
            sentences = text.split('.')
            return [s.strip() for s in sentences if len(s.strip()) > 20][:num_sentences]

# Initialize the enhanced summarizer
summarizer = EnhancedSummarizer()

def text_to_bullets(sentences, max_bullets=5):
    """Convert sentences to formatted bullet points"""
    bullets = []
    for sentence in sentences[:max_bullets]:
        clean_sentence = sentence.strip()
        if len(clean_sentence) > 15:
            # Ensure proper punctuation
            if not clean_sentence.endswith(('.', '!', '?')):
                clean_sentence += '.'
            # Capitalize first letter
            if clean_sentence and not clean_sentence[0].isupper():
                clean_sentence = clean_sentence[0].upper() + clean_sentence[1:]
            bullets.append(clean_sentence)
    
    return bullets

@local_summarizer.route('/')
def index():
    return render_template('index.html')

@local_summarizer.route('/summarize', methods=['POST'])
def summarize_text():
    try:
        data = request.get_json()
        text = data.get('text', '')
        
        if not text.strip():
            return jsonify({'error': 'Please enter some text to summarize'})
        
        if len(text) < 30:
            return jsonify({'error': 'Text is too short. Please enter at least 30 characters.'})
        
        print(f"Processing text of length: {len(text)}")
        
        # Generate summary
        summary_sentences = summarizer.summarize(text, num_sentences=6)
        summary_text = ' '.join(summary_sentences)
        
        # Convert to bullet points
        bullet_points = text_to_bullets(summary_sentences)
        
        # Calculate compression ratio
        compression_ratio = round((1 - len(summary_text) / len(text)) * 100, 1)
        
        # Format response
        response = {
            'success': True,
            'original_length': len(text),
            'summary_length': len(summary_text),
            'compression_ratio': compression_ratio,
            'bullet_points': bullet_points,
            'summary_text': summary_text,
            'method': 'enhanced_extractive'
        }
        
        print(f"Summary generated with {len(bullet_points)} bullet points ({compression_ratio}% compression)")
        return jsonify(response)
        
    except Exception as e:
        print(f"Error: {str(e)}")
        return jsonify({'error': f'An error occurred: {str(e)}'})

@local_summarizer.route('/health')
def health_check():
    return jsonify({'status': 'healthy', 'method': 'enhanced_summarization'})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print("🚀 Enhanced Text Summarizer Application Started!")
    print(f"📍 Visit http://localhost:{port} to use the summarizer")
    print("📊 Features: Enhanced scoring, Stop word filtering, Compression metrics")
    local_summarizer.run(debug=False, host='0.0.0.0', port=port)
