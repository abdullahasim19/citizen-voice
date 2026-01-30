# Citizen Voice 🏙️

**AI-Powered Urban Feedback Analysis Platform for Sustainable Cities**

A web platform that uses Natural Language Processing to analyze citizen complaints and suggestions about urban transportation, automatically categorizing issues, detecting sentiment, and visualizing problem hotspots to help city planners make data-driven decisions.

## 🎯 Problem Statement

In Lahore and other Pakistani cities, citizens frequently report issues about traffic congestion, broken roads, and unsafe pedestrian crossings on social media and government portals. However, this feedback remains unstructured and difficult to act upon. Municipal authorities lack tools to systematically analyze thousands of complaints and identify priority areas.

## 💡 Solution

Citizen Voice bridges the gap between citizen voices and urban planning decisions by:
- Automatically categorizing complaints (traffic, roads, public transit, pedestrian safety)
- Analyzing sentiment to prioritize urgent issues
- Visualizing problem hotspots on interactive maps
- Generating actionable insights for city planners

## 🛠️ Tech Stack

- **Backend:** Python, Flask, spaCy, Transformers
- **Frontend:** React.js, Leaflet Maps, Chart.js
- **Database:** PostgreSQL
- **NLP:** Sentiment Analysis, Text Classification, Named Entity Recognition

## 🚀 Features

- 📊 Real-time complaint categorization
- 🗺️ Interactive heatmap of urban issues
- 📈 Trend analysis and reporting
- 🔍 Sentiment-based priority scoring
- 📱 Responsive design for all devices

## 📁 Project Structure

```
citizen-voice/
├── backend/
│   ├── app.py              # Flask application
│   ├── nlp_processor.py    # NLP pipeline
│   ├── models.py           # Database models
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── App.jsx
│   │   └── index.jsx
│   └── package.json
├── data/
│   └── sample_complaints.json
└── README.md
```

## 🏃 Quick Start

### Backend
```bash
cd backend
pip install -r requirements.txt
python app.py
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

## 🎓 AISS Relevance

This project directly embodies AISS's core mission:
- **Participatory Design:** Citizens contribute feedback that shapes urban planning
- **AI for Sustainability:** NLP transforms unstructured data into actionable insights
- **Human-Centered:** Designed with community input for usability

## 👤 Author

**Abdullah Asim**
Software Engineer | AI for Sustainable Societies
[GitHub](https://github.com/abdullahasim19) | [LinkedIn](https://linkedin.com/in/abdullah-asim-25593a19b)

## 📄 License

MIT License
