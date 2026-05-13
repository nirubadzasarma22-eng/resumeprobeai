import json
import math
import re
import random
from collections import Counter

class LocalNLPModel:
    def __init__(self, dataset_path="intents.json"):
        self.dataset_path = dataset_path
        self.intents = []
        self.vocab = set()
        self.idf = {}
        self.documents = []
        self.labels = []
        self.load_data()
        
    def load_data(self):
        try:
            with open(self.dataset_path, 'r', encoding='utf-8') as f:
                self.intents = json.load(f)
        except FileNotFoundError:
            self.intents = []
        self.train()

    def preprocess(self, text):
        text = text.lower()
        # Remove punctuation
        text = re.sub(r'[^a-z0-9\s]', '', text)
        return text.split()

    def train(self):
        """Train the TF-IDF model on the dataset"""
        self.documents = []
        self.labels = []
        self.vocab = set()
        
        for intent in self.intents:
            for pattern in intent['patterns']:
                words = self.preprocess(pattern)
                self.vocab.update(words)
                self.documents.append(words)
                self.labels.append(intent['tag'])
                
        # Calculate Inverse Document Frequency (IDF)
        N = len(self.documents)
        self.idf = {}
        if N > 0:
            for word in self.vocab:
                doc_count = sum(1 for doc in self.documents if word in doc)
                self.idf[word] = math.log((N + 1) / (doc_count + 1)) + 1

    def get_tfidf(self, words):
        """Calculate Term Frequency-Inverse Document Frequency for given words"""
        tf = Counter(words)
        total_words = len(words)
        tfidf = {}
        if total_words > 0:
            for word in tf:
                if word in self.vocab:
                    tfidf[word] = (tf[word] / total_words) * self.idf.get(word, 0)
        return tfidf

    def cosine_similarity(self, vec1, vec2):
        """Calculate Cosine Similarity between two vectors"""
        intersection = set(vec1.keys()) & set(vec2.keys())
        numerator = sum([vec1[x] * vec2[x] for x in intersection])
        
        sum1 = sum([val**2 for val in vec1.values()])
        sum2 = sum([val**2 for val in vec2.values()])
        denominator = math.sqrt(sum1) * math.sqrt(sum2)
        
        if not denominator:
            return 0.0
        else:
            return float(numerator) / denominator

    def predict(self, text):
        """Predict the intent of the text"""
        words = self.preprocess(text)
        if not words:
            return None, 0.0
            
        vec_input = self.get_tfidf(words)
        best_score = 0.0
        best_intent = None
        
        for i, doc in enumerate(self.documents):
            vec_doc = self.get_tfidf(doc)
            score = self.cosine_similarity(vec_input, vec_doc)
            if score > best_score:
                best_score = score
                best_intent = self.labels[i]
                
        return best_intent, best_score

    def get_response(self, tag):
        """Fetch a random response for the given tag"""
        for intent in self.intents:
            if intent['tag'] == tag:
                return random.choice(intent['responses'])
        return "I don't have a response for that."

    def learn_new_intent(self, user_question, correct_response):
        """Self-learning functionality: Save new pattern and retrain"""
        # Check if question is somewhat similar to existing pattern, to group them
        # (For simplicity, just adding as a new specific intent)
        new_tag = "learned_" + str(len(self.intents))
        new_intent = {
            "tag": new_tag,
            "patterns": [user_question],
            "responses": [correct_response]
        }
        self.intents.append(new_intent)
        with open(self.dataset_path, 'w', encoding='utf-8') as f:
            json.dump(self.intents, f, indent=4)
        print(f"Learned new intent: '{user_question}' -> '{correct_response}'")
        self.train() # Retrain model dynamically
        return True
