# Mood Music

A smart music recommendation application that uses AI to understand your emotions and find the perfect songs to match your mood.

## Overview

Mood Music combines OpenAI's language understanding capabilities with Spotify's extensive music library and the ReccoBeats recommendation engine to deliver personalized music recommendations based on your emotional state. Simply describe how you're feeling, and the application will analyze your mood, search for matching songs, and provide curated recommendations.

Spotify's `/v1/recommendations` and `/v1/audio-features` endpoints were deprecated for new applications, so recommendations and audio-feature analysis are powered by **ReccoBeats** (https://reccobeats.com). Spotify is still used for search, track metadata, and playback links.

## Features

### Mood-Based Recommendations
- Describe your current emotional state in natural language
- AI analyzes your mood and translates it into musical characteristics
- Receives song recommendations from Spotify that match your emotional profile
- AI evaluates and ranks recommendations based on mood alignment

### Song Discovery
- Find similar songs based on a track you already love
- Analyzes audio features to identify musically similar tracks
- Provides detailed explanations of why songs are similar

### History Tracking
- Automatically saves all mood searches and song discoveries
- Review past recommendations and rediscover songs
- Track your musical journey over time

### Audio Analysis
- View detailed audio features for each recommended song
- Understand the technical characteristics (energy, valence, tempo, etc.)
- Compare song features with your mood profile

## Technology Stack

- **Streamlit**: Web application framework
- **OpenAI API**: Natural language processing and mood analysis
- **ReccoBeats API**: Track recommendations and audio features (replaces Spotify's deprecated endpoints)
- **Spotify API**: Track search, metadata enrichment, and playback links
- **SQLite**: Local database for history storage
- **Python**: Core programming language

## Prerequisites

- Python 3.7 or higher
- OpenAI API key
- Spotify Developer credentials (Client ID and Client Secret)

## Installation

1. Clone the repository
```bash
git clone https://github.com/yourusername/mood-music.git
cd mood-music
```

2. Install required packages
```bash
pip install -r requirements.txt
```

3. Create a `.env` file in the project root directory with your API credentials:
```
OPENAI_API_KEY=your_openai_api_key_here
SPOTIFY_CLIENT_ID=your_spotify_client_id_here
SPOTIFY_CLIENT_SECRET=your_spotify_client_secret_here
```

## Getting API Credentials

### OpenAI API Key
1. Visit https://platform.openai.com/
2. Sign up or log in to your account
3. Navigate to API keys section
4. Create a new API key

### Spotify API Credentials
1. Visit https://developer.spotify.com/dashboard
2. Log in with your Spotify account
3. Create a new app
4. Copy the Client ID and Client Secret

## Usage

1. Start the application:
```bash
streamlit run app.py
```

2. Open your web browser and navigate to the provided local URL (typically `http://localhost:8501`)

3. Use the application:
   - **Mood Search**: Describe your feelings in the text area and click the search button
   - **Song Discovery**: Enter a song name to find similar tracks
   - **History**: Review your past searches and discoveries in the sidebar

## How It Works

1. **User Input**: You describe your mood or emotional state in natural language
2. **Mood Analysis**: OpenAI analyzes the text and extracts musical features (energy, valence, tempo, etc.)
3. **Song Search**: The application queries Spotify for songs matching the identified features
4. **Evaluation**: OpenAI evaluates the recommendations to ensure they align with your mood
5. **Results**: You receive a curated list of songs with audio previews and detailed information

## Audio Features Explained

- **Energy**: Intensity and activity level (0-100)
- **Valence**: Musical positivity or happiness (0-100)
- **Danceability**: Suitability for dancing (0-100)
- **Tempo**: Speed in beats per minute
- **Acousticness**: Amount of acoustic sound (0-100)
- **Instrumentalness**: Presence of vocals vs instruments (0-100)
- **Speechiness**: Presence of spoken words (0-100)
- **Liveness**: Likelihood of live performance (0-100)

## Database

The application uses SQLite to store:
- Mood-based search history
- Song discovery sessions
- Audio features for recommended tracks
- AI evaluations of recommendations

Database file: `mood_music.db` (created automatically on first run)

## Project Structure

```
mood-music/
├── app.py              # Main Streamlit application
├── database.py         # Database handler and operations
├── requirements.txt    # Python dependencies
├── .env               # Environment variables (not in repo)
└── mood_music.db      # SQLite database (created at runtime)
```

## Customization

You can adjust the number of song recommendations using the slider in the sidebar (5-20 songs).

## Troubleshooting

### Common Issues

**Application won't start**
- Verify all dependencies are installed: `pip install -r requirements.txt`
- Check Python version: `python --version` (should be 3.7+)

**No recommendations returned**
- Verify your API keys are correctly set in the `.env` file
- Check your OpenAI account has available credits
- Ensure Spotify credentials are valid

**Database errors**
- Delete `mood_music.db` file and restart the application
- The database will be recreated automatically

## Privacy

- All data is stored locally in the SQLite database
- No personal information is sent to external services except:
  - Your mood descriptions to OpenAI for analysis
  - Search queries to Spotify for music recommendations

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## License

This project is provided as-is for educational and personal use.

## Acknowledgments

- OpenAI for natural language processing capabilities
- Spotify for comprehensive music data and API
- Streamlit for the web application framework
