import streamlit as st
import requests
from datetime import datetime, timedelta
import os

# YouTube API Key
API_KEY = "Enter your API Key here"  # Or use os.getenv("API_KEY") if you set it in Streamlit Secrets

YOUTUBE_SEARCH_URL = "https://www.googleapis.com/youtube/v3/search"
YOUTUBE_VIDEO_URL = "https://www.googleapis.com/youtube/v3/videos"
YOUTUBE_CHANNEL_URL = "https://www.googleapis.com/youtube/v3/channels"

# Streamlit App Title
st.title("YouTube Viral Topics Tool - Eternal Enigma Niche")

# Input Fields
days = st.number_input("Enter Days to Search (1-30):", min_value=1, max_value=30, value=7)
use_date_filter = st.checkbox("Filter by recent uploads only (last N days)?", value=False)

# List of Eternal Enigma niche keywords (broader for better results)
keywords = [
    "Quantum Physics",
    "Observer Effect",
    "Consciousness",
    "Simulation Theory",
    "Multiverse",
    "Parallel Universe",
    "Black Holes",
    "Wormholes",
    "White Holes",
    "Einstein Relativity",
    "Spacetime",
    "Time Travel",
    "String Theory",
    "Hidden Dimensions",
    "Quantum Reality"
]

# Fetch Data Button
if st.button("Fetch Data"):
    try:
        # Calculate date range if filter is ON
        start_date = (datetime.utcnow() - timedelta(days=int(days))).isoformat("T") + "Z" if use_date_filter else None
        all_results = []

        # Iterate over the list of keywords
        for keyword in keywords:
            st.write(f"🔍 Searching for keyword: {keyword}")

            # Define search parameters
            search_params = {
                "part": "snippet",
                "q": keyword,
                "type": "video",
                "order": "relevance",   # broader search
                "maxResults": 10,
                "key": API_KEY,
            }

            # Apply date filter only if selected
            if use_date_filter and start_date:
                search_params["publishedAfter"] = start_date

            # Fetch video data
            response = requests.get(YOUTUBE_SEARCH_URL, params=search_params)
            data = response.json()

            if "items" not in data or not data["items"]:
                st.warning(f"No videos found for keyword: {keyword}")
                continue

            videos = data["items"]
            video_ids = [video["id"]["videoId"] for video in videos if "id" in video and "videoId" in video["id"]]
            channel_ids = [video["snippet"]["channelId"] for video in videos if "snippet" in video and "channelId" in video["snippet"]]

            if not video_ids or not channel_ids:
                st.warning(f"Skipping keyword: {keyword} due to missing video/channel data.")
                continue

            # Fetch video statistics
            stats_params = {"part": "statistics", "id": ",".join(video_ids), "key": API_KEY}
            stats_response = requests.get(YOUTUBE_VIDEO_URL, params=stats_params)
            stats_data = stats_response.json()

            if "items" not in stats_data or not stats_data["items"]:
                st.warning(f"Failed to fetch video statistics for keyword: {keyword}")
                continue

            # Fetch channel statistics
            channel_params = {"part": "statistics", "id": ",".join(channel_ids), "key": API_KEY}
            channel_response = requests.get(YOUTUBE_CHANNEL_URL, params=channel_params)
            channel_data = channel_response.json()

            if "items" not in channel_data or not channel_data["items"]:
                st.warning(f"Failed to fetch channel statistics for keyword: {keyword}")
                continue

            stats = stats_data["items"]
            channels = channel_data["items"]

            # Collect results
            for video, stat, channel in zip(videos, stats, channels):
                title = video["snippet"].get("title", "N/A")
                description = video["snippet"].get("description", "")[:200]
                video_url = f"https://www.youtube.com/watch?v={video['id']['videoId']}"
                views = int(stat["statistics"].get("viewCount", 0))
                subs = int(channel["statistics"].get("subscriberCount", 0))

                # ✅ Allow channels with up to 100k subscribers
                if subs < 100000:
                    all_results.append({
                        "Title": title,
                        "Description": description,
                        "URL": video_url,
                        "Views": views,
                        "Subscribers": subs
                    })

        # Display results
        if all_results:
            st.success(f"✅ Found {len(all_results)} results across all keywords!")
            sorted_results = sorted(all_results, key=lambda x: x["Views"], reverse=True)  # sort by views
            for result in sorted_results:
                st.markdown(
                    f"**Title:** {result['Title']}  \n"
                    f"**Description:** {result['Description']}  \n"
                    f"**URL:** [Watch Video]({result['URL']})  \n"
                    f"**Views:** {result['Views']}  \n"
                    f"**Subscribers:** {result['Subscribers']}"
                )
                st.write("---")
        else:
            st.warning("⚠️ No results found with current filters. Try unchecking the date filter or increasing subscriber limit.")

    except Exception as e:
        st.error(f"An error occurred: {e}")
