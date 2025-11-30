import json
import random
from collections import Counter

class HybridRecommender:
    def __init__(self, products_file='products.json'):
        self.products = self._load_products(products_file)
        self.product_map = {p['id']: p for p in self.products}
        
        # In-memory stores
        self.popularity = Counter()  # Product ID -> View Count
        self.user_profiles = {}      # User ID -> {'history': [], 'wishlist': [], 'interest': None}
        self.similarity_matrix = self._build_mock_similarity()

    def _load_products(self, filepath):
        try:
            with open(filepath, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return []

    def _build_mock_similarity(self):
        # Mock item-item similarity based on category
        sim = {}
        for p1 in self.products:
            sim[p1['id']] = {}
            for p2 in self.products:
                if p1['id'] == p2['id']:
                    continue
                score = 0.0
                if p1['category'] == p2['category']:
                    score += 0.5
                # Simple tag overlap
                common_tags = set(p1.get('tags', [])) & set(p2.get('tags', []))
                score += len(common_tags) * 0.2
                
                if score > 0:
                    sim[p1['id']][p2['id']] = min(score, 1.0) # Cap at 1.0
        return sim

    def get_user_profile(self, user_id):
        if user_id not in self.user_profiles:
            self.user_profiles[user_id] = {'history': [], 'wishlist': [], 'interest': None}
        return self.user_profiles[user_id]

    def track_event(self, user_id, event_type, product_id=None, interest=None):
        profile = self.get_user_profile(user_id)
        
        if event_type == 'view':
            if product_id:
                profile['history'].append(product_id)
                self.popularity[product_id] += 1
        elif event_type == 'wishlist':
            if product_id and product_id not in profile['wishlist']:
                profile['wishlist'].append(product_id)
                # Wishlist boosts popularity more
                self.popularity[product_id] += 3
        elif event_type == 'interest':
            profile['interest'] = interest

    def recommend(self, user_id, limit=5):
        profile = self.get_user_profile(user_id)
        interest = profile.get('interest')
        
        candidates = []
        
        # 1. Filter by interest (if set)
        if interest:
            candidates = [p for p in self.products if p['category'].lower() == interest.lower()]
        else:
            candidates = self.products

        # 2. Calculate Scores
        scored_candidates = []
        max_pop = max(self.popularity.values()) if self.popularity else 1

        for p in candidates:
            pid = p['id']
            
            # A. Popularity Score (0.0 - 1.0)
            pop_score = self.popularity[pid] / max_pop
            
            # B. Similarity Score (Boost based on history/wishlist)
            sim_score = 0.0
            # Look at last 3 viewed items
            recent_history = profile['history'][-3:] + profile['wishlist']
            if recent_history:
                for hist_pid in recent_history:
                    # Get similarity between candidate (pid) and history item (hist_pid)
                    s = self.similarity_matrix.get(hist_pid, {}).get(pid, 0.0)
                    sim_score = max(sim_score, s) # Take max similarity found
            
            # C. Hybrid Blending
            # Weights: Interest is filter, so implicit. 
            # Pop: 0.3, Sim: 0.7 (Personalization preferred)
            final_score = (pop_score * 0.3) + (sim_score * 0.7)
            
            scored_candidates.append({
                **p,
                'score': final_score,
                'debug': {'pop': pop_score, 'sim': sim_score}
            })

        # 3. Sort and Return
        scored_candidates.sort(key=lambda x: x['score'], reverse=True)
        return scored_candidates[:limit]
