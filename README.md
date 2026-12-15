# ⚽ AI Sports Odds & Risk Analysis Agent

An autonomous AI agent built with **Python**, **Google Gemini API (`google-genai`)**, and **Streamlit** that performs real-time web research and multimodal bet slip auditing for sports fixtures.

## 🚀 Key Features

- **Autonomous Live Web Search (Custom Tool / Function Calling):** Equipped with a custom Python search tool (`ddgs`) allowing the LLM to autonomously query up-to-date match fixtures, injury reports, suspensions, and team form before generating insights.
- **Daily Coupon & Value Generator (Module 1):** Analyzes upcoming matches across major leagues based on user-defined risk strategies (Low, Balanced Value, High Odds) and provides statistical reasoning for every selection.
- **Multimodal Bet Slip Auditor (Module 2):** Accepts both plain text and uploaded bet slip screenshots (`PNG/JPG`), extracts selections via vision capabilities, verifies current squad news via web search, identifies the "weakest link," and assigns a 10-point confidence score.

## 🛠️ Tech Stack

- **LLM & SDK:** Google Gemini (`gemini-3.5-flash-lite`) via `google-genai` SDK
- **Agentic Pattern:** Tool Use / Function Calling + Multimodal Vision
- **Web Search Engine:** DuckDuckGo Search (`ddgs`)
- **Frontend UI:** Streamlit
- **Environment Management:** `venv`, `python-dotenv`

## ⚙️ Local Setup

1. Clone the repository:
   ```bash
   git clone [https://github.com/KULLANICI_ADIN/ai-sports-analysis-agent.git](https://github.com/KULLANICI_ADIN/ai-sports-analysis-agent.git)
   cd ai-sports-analysis-agent