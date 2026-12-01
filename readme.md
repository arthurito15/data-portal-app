cd data-portal-app
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # then put your real ANTHROPIC_API_KEY in it
export $(cat .env | xargs)  # Windows: set the variables manually
uvicorn main:app --reload


--