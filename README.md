# A bilingual fleet support assistant

What should an assistant say when its documentation cannot answer a question? This English and French retrieval prototype cites one support article or defers to a person. It runs locally and needs no external API key.

The offline fixture passes 6 of 6 checks, including two questions outside the article collection.

## Run the example

Use Python 3.11 or 3.12 in a virtual environment. Run these commands from the repository root.

```sh
python -m pip install -r requirements.txt
python assistant.py
python assistant.py example.json -o report.json
python -m unittest -v
```

[Sample input](example.json) · [Example output](result.json) · [Implementation](assistant.py) · [Tests](test_assistant.py)

## How it works

Each article has example questions, a unique ID and two approved responses. Character n-grams support spelling variations and accents. Rank by cosine similarity. A result must clear an absolute threshold and beat the runner-up by a minimum margin. The JSON report compares returned IDs, including abstentions, to a small labeled set.

For a local HTTP interface, install `python -m pip install fastapi uvicorn` and run `python -m uvicorn api:app --host 127.0.0.1`. Try [the API form](http://127.0.0.1:8000/docs) and send a POST to `/answer` with `{"query":"Comment revoir un trajet ?", "language":"fr"}`.

The optional `encoder` argument accepts a locally installed sentence transformer with an `encode` method. Recalibrate both thresholds when changing the encoder. The reference results use TF-IDF.

## Interpretation and limits

I have worked with transformer assistants for customer service. This public comparison focuses on retrieval and abstention. The three fictional articles illustrate a test product. Evaluate on independent paraphrases, adversarial queries and missing topics before deployment.

Author · Cedric Singa
