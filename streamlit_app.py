import streamlit as st
from recommender import HybridRecommender
import pandas as pd

# Initialize Recommender
# Removed cache to ensure latest data (images) are loaded
def get_recommender():
    return HybridRecommender()

recommender = get_recommender()

st.set_page_config(page_title="Hybrid Recommender Demo", layout="wide")

# Session State Initialization
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'user_id' not in st.session_state:
    st.session_state.user_id = None
if 'interest' not in st.session_state:
    st.session_state.interest = 'Electronics'

# --- Login Screen ---
if not st.session_state.logged_in:
    st.title("Welcome to Hybrid Recommender")
    st.markdown("Please select a demo user to continue:")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("Login as Alice", use_container_width=True):
            st.session_state.user_id = 'Alice'
            st.session_state.logged_in = True
            st.rerun()
        st.caption("Loves Electronics")
        
    with col2:
        if st.button("Login as Bob", use_container_width=True):
            st.session_state.user_id = 'Bob'
            st.session_state.logged_in = True
            st.rerun()
        st.caption("Fitness Enthusiast")
        
    with col3:
        if st.button("Login as Charlie", use_container_width=True):
            st.session_state.user_id = 'Charlie'
            st.session_state.logged_in = True
            st.rerun()
        st.caption("New User (Cold Start)")
        
    st.stop() # Stop execution here if not logged in

# --- Main Dashboard ---

# Sidebar
st.sidebar.title(f"Welcome, {st.session_state.user_id}")
if st.sidebar.button("Logout"):
    st.session_state.logged_in = False
    st.session_state.user_id = None
    st.rerun()

st.sidebar.markdown("---")
st.sidebar.subheader("Interest")
selected_interest = st.sidebar.radio(
    "Select Interest",
    ["Electronics", "Fitness", "Gardening"],
    index=["Electronics", "Fitness", "Gardening"].index(st.session_state.interest)
)

if selected_interest != st.session_state.interest:
    st.session_state.interest = selected_interest
    recommender.track_event(st.session_state.user_id, 'interest', interest=selected_interest)
    st.rerun()

# Main Content
st.title("Hybrid Recommendation System")

col1, col2 = st.columns([2, 1])

with col1:
    st.subheader(f"Recommendations for {st.session_state.user_id}")
    st.caption(f"Based on Interest: {st.session_state.interest} + History")
    
    recs = recommender.recommend(st.session_state.user_id, limit=6)
    
    # Display as grid
    cols = st.columns(3)
    for i, p in enumerate(recs):
        with cols[i % 3]:
            with st.container(border=True):
                st.image(p['image'], use_container_width=True)
                st.markdown(f"**{p['name']}**")
                st.caption(f"${p['price']}")
                st.markdown(f"Score: `{p['score']:.2f}`")
                
                # Debug info expander
                with st.expander("Score Details"):
                    st.write(f"Pop: {p['debug']['pop']:.2f}")
                    st.write(f"Sim: {p['debug']['sim']:.2f}")
                
                if st.button("Add to Wishlist", key=f"add_{p['id']}"):
                    recommender.track_event(st.session_state.user_id, 'wishlist', product_id=p['id'])
                    st.toast(f"Added {p['name']} to wishlist!")
                    st.rerun()

with col2:
    st.subheader("Your Wishlist")
    profile = recommender.get_user_profile(st.session_state.user_id)
    wishlist_ids = profile['wishlist']
    
    if wishlist_ids:
        for pid in wishlist_ids:
            p = recommender.product_map.get(pid)
            if p:
                with st.container(border=True):
                    st.write(f"❤️ {p['name']}")
    else:
        st.info("Wishlist is empty")

    st.markdown("---")
    st.subheader("Debug: User Profile")
    st.json(profile)
