import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime
import random

# Import your existing modules
from sentiment import analyse_senti, final_label
from connectors.mock_gmail import fetch_gmail
from connectors.mock_twt import fetch_mock_twt_messages

# Page configuration
st.set_page_config(
    page_title="🎭 Sentiment Dashboard",
    page_icon="🎭",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .metric-container {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 15px;
        color: white;
        text-align: center;
        margin: 0.5rem 0;
    }
    
    .positive-metric {
        background: linear-gradient(135deg, #4CAF50 0%, #66BB6A 100%);
    }
    
    .negative-metric {
        background: linear-gradient(135deg, #F44336 0%, #EF5350 100%);
    }
    
    .neutral-metric {
        background: linear-gradient(135deg, #FF9800 0%, #FFA726 100%);
    }
    
    .message-card {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        border-left: 4px solid #ddd;
        box-shadow: 0 2px 5px rgba(0,0,0,0.1);
    }
    
    .positive-card {
        border-left-color: #4CAF50;
        background: linear-gradient(135deg, #f1f8e9 0%, #e8f5e8 100%);
    }
    
    .negative-card {
        border-left-color: #F44336;
        background: linear-gradient(135deg, #ffebee 0%, #fce4ec 100%);
    }
    
    .neutral-card {
        border-left-color: #FF9800;
        background: linear-gradient(135deg, #fff3e0 0%, #ffe0b2 100%);
    }
    
    .sentiment-badge {
        display: inline-block;
        padding: 0.25rem 0.5rem;
        border-radius: 15px;
        color: white;
        font-size: 0.8rem;
        font-weight: bold;
    }
    
    .positive-badge { background: #4CAF50; }
    .negative-badge { background: #F44336; }
    .neutral-badge { background: #FF9800; }
</style>
""", unsafe_allow_html=True)

@st.cache_data(ttl=30)  # Cache for 30 seconds
def get_all_messages():
    """Fetch messages from both sources and analyze sentiment"""
    try:
        # Get messages from both sources
        gmail_messages = fetch_gmail(6)
        twitter_messages = fetch_mock_twt_messages(6)
        
        all_messages = gmail_messages + twitter_messages
        
        # Analyze sentiment for each message
        for message in all_messages:
            try:
                sentiment_result = analyse_senti(message['message'])
                message['sentiment'] = final_label(
                    sentiment_result['model_label'], 
                    sentiment_result['score']
                )
                message['confidence'] = sentiment_result['score']
            except Exception as e:
                # Fallback if sentiment analysis fails
                message['sentiment'] = 'NEUTRAL'
                message['confidence'] = 0.5
        
        # Sort by timestamp (newest first)
        try:
            all_messages.sort(
                key=lambda x: datetime.fromisoformat(x['timestamp'].replace('Z', '+00:00')), 
                reverse=True
            )
        except:
            # If timestamp sorting fails, just shuffle for variety
            random.shuffle(all_messages)
            
        return all_messages
        
    except Exception as e:
        st.error(f"Error loading messages: {str(e)}")
        return []

def display_message(message):
    """Display a single message with sentiment styling"""
    sentiment = message.get('sentiment', 'NEUTRAL').lower()
    confidence = message.get('confidence', 0.5)
    
    # Format timestamp
    try:
        timestamp = datetime.fromisoformat(message['timestamp'].replace('Z', '+00:00'))
        time_str = timestamp.strftime("%m/%d %H:%M")
    except:
        time_str = "Now"
    
    # Choose card style based on sentiment
    card_class = f"{sentiment}-card" if sentiment in ['positive', 'negative', 'neutral'] else ""
    badge_class = f"{sentiment}-badge" if sentiment in ['positive', 'negative', 'neutral'] else "neutral-badge"
    
    st.markdown(f"""
    <div class="message-card {card_class}">
        <div style="display: flex; justify-content: space-between; margin-bottom: 10px;">
            <strong style="color: #333;">📧 {message.get('source', 'Unknown')}</strong>
            <small style="color: #666;">{message.get('user', 'Unknown')}</small>
        </div>
        <div style="margin-bottom: 10px; line-height: 1.4; color: #333;">
            {message.get('message', 'No content')}
        </div>
        <div style="display: flex; justify-content: space-between; align-items: center;">
            <small style="color: #666;">🕒 {time_str}</small>
            <span class="sentiment-badge {badge_class}">
                {message.get('sentiment', 'NEUTRAL')} ({confidence:.0%})
            </span>
        </div>
    </div>
    """, unsafe_allow_html=True)

def main():
    # Header
    st.markdown("<h1 style='text-align: center; color: #333;'>🎭 Social Media Sentiment Dashboard</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #666; margin-bottom: 2rem;'>Real-time sentiment analysis of social media messages</p>", unsafe_allow_html=True)
    
    # Refresh button
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🔄 Refresh Data", type="primary", use_container_width=True):
            st.cache_data.clear()
            st.rerun()
    
    st.markdown("---")
    
    # Load messages
    with st.spinner("📡 Loading messages..."):
        messages = get_all_messages()
    
    if not messages:
        st.error("❌ No messages could be loaded. Please check your data sources.")
        return
    
    # Calculate statistics
    total_messages = len(messages)
    sentiments = [msg.get('sentiment', 'NEUTRAL') for msg in messages]
    positive_count = sentiments.count('POSITIVE')
    negative_count = sentiments.count('NEGATIVE')
    neutral_count = sentiments.count('NEUTRAL')
    
    # Display metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="metric-container">
            <h2 style="margin: 0; color: white;">{total_messages}</h2>
            <p style="margin: 0; color: rgba(255,255,255,0.8);">📊 Total Messages</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        pos_pct = (positive_count / total_messages * 100) if total_messages > 0 else 0
        st.markdown(f"""
        <div class="metric-container positive-metric">
            <h2 style="margin: 0; color: white;">{positive_count}</h2>
            <p style="margin: 0; color: rgba(255,255,255,0.8);">✅ Positive ({pos_pct:.1f}%)</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        neg_pct = (negative_count / total_messages * 100) if total_messages > 0 else 0
        st.markdown(f"""
        <div class="metric-container negative-metric">
            <h2 style="margin: 0; color: white;">{negative_count}</h2>
            <p style="margin: 0; color: rgba(255,255,255,0.8);">❌ Negative ({neg_pct:.1f}%)</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        neu_pct = (neutral_count / total_messages * 100) if total_messages > 0 else 0
        st.markdown(f"""
        <div class="metric-container neutral-metric">
            <h2 style="margin: 0; color: white;">{neutral_count}</h2>
            <p style="margin: 0; color: rgba(255,255,255,0.8);">⚪ Neutral ({neu_pct:.1f}%)</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("📱 Recent Messages")
        
        # Display all messages
        for message in messages:
            display_message(message)
    
    with col2:
        st.subheader("📊 Sentiment Distribution")
        
        # Create pie chart
        if total_messages > 0:
            fig = go.Figure(data=[go.Pie(
                labels=['Positive', 'Negative', 'Neutral'],
                values=[positive_count, negative_count, neutral_count],
                hole=0.4,
                marker=dict(
                    colors=['#4CAF50', '#F44336', '#FF9800'],
                    line=dict(color='#FFFFFF', width=2)
                ),
                textinfo='label+percent',
                textfont=dict(size=12, color='white'),
                hovertemplate='<b>%{label}</b><br>Count: %{value}<br>Percentage: %{percent}<extra></extra>'
            )])
            
            fig.update_layout(
                showlegend=True,
                height=300,
                margin=dict(t=20, b=20, l=20, r=20),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(size=11)
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        # Additional stats
        st.subheader("📈 Statistics")
        
        # Source breakdown
        sources = {}
        for msg in messages:
            source = msg.get('source', 'Unknown')
            sources[source] = sources.get(source, 0) + 1
        
        st.write("**Message Sources:**")
        for source, count in sources.items():
            pct = (count / total_messages * 100) if total_messages > 0 else 0
            st.write(f"• {source}: {count} ({pct:.1f}%)")
        
        # Confidence levels
        if messages:
            confidences = [msg.get('confidence', 0.5) for msg in messages]
            avg_confidence = sum(confidences) / len(confidences)
            high_confidence = sum(1 for c in confidences if c > 0.8)
            
            st.write("**Confidence Analysis:**")
            st.write(f"• Average: {avg_confidence:.1%}")
            st.write(f"• High confidence (>80%): {high_confidence}/{total_messages}")
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666; padding: 1rem;'>
        <p>💡 <strong>Tip:</strong> Click 'Refresh Data' to get new messages</p>
        <p>🔄 Data automatically refreshes every 30 seconds</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()