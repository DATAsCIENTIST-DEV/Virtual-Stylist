Virtual Stylist (Streamlit + Gemini AI)

A simple Streamlit-based fashion assistant powered by Google Gemini API.
It helps users get outfit suggestions and can optionally fetch brand collections (beta).

Features

Virtual Stylist powered by Gemini API

Chat interface for outfit recommendations

Optional local RAG-ish chat using your own text data

Brand scraping (beta) for Khaadi / Sapphire / Ethnic / J. collections

Simple, lightweight app (no FastAPI / Pinecone required)

 Installation
1. Clone this repository
git clone https://github.com/yourusername/virtual-stylist.git
cd virtual-stylist

2. Install dependencies
pip install -r requirements.txt

3. Add your API key

Create a .env file in the project root:

GEMINI_API_KEY=your_api_key_here

▶️ Run the App
streamlit run app.py


Open the local URL shown in terminal (usually http://localhost:8501) in your browser.

📂 Project Structure
virtual-stylist/
│── app.py              # Main Streamlit app
│── requirements.txt    # Python dependencies
│── .env                # API key (not pushed to GitHub)
│── utils/              # Helper scripts (optional)
│── data/               # Local data for RAG-ish chat
│── README.md           # Project documentation

 Upcoming Features

More fashion brands scraping support

Enhanced search & filters

Save outfits to profile

 Contributing

Pull requests are welcome. For major changes, please open an issue first to discuss.

📜 License

This project is open-source and available under the MIT License.
