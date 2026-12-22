"""A bilingual fleet support assistant."""

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer


class HelpDesk:
    def __init__(self, data, encoder=None):
        self.articles=data["articles"]
        self.limit=data["minimum_score"]
        self.margin=data["minimum_margin"]
        if not self.articles or len({r["id"] for r in self.articles})!=len(self.articles):
            raise ValueError("Expected unique article IDs")
        if not (0<self.limit<=1 and 0<=self.margin<=1):
            raise ValueError("Check acceptance thresholds")
        texts=[" ".join(row["questions"]) for row in self.articles]
        self.encoder=encoder
        if encoder is None:
            self.vectorizer=TfidfVectorizer(analyzer="char_wb", ngram_range=(3,5), strip_accents="unicode")
            self.matrix=self.vectorizer.fit_transform(texts)
        else:
            self.matrix=encoder.encode(texts,normalize_embeddings=True)

    def answer(self, query, language):
        if language not in ("en","fr"):
            raise ValueError("Choose en or fr")
        if self.encoder is None:
            q=self.vectorizer.transform([query])
            scores=(self.matrix @ q.T).toarray().ravel()
        else:
            q=self.encoder.encode([query],normalize_embeddings=True)
            scores=(self.matrix @ q.T).ravel()
        order=np.argsort(-scores)
        first=order[0]
        second=float(scores[order[1]]) if len(order)>1 else 0
        article=self.articles[first]
        score=float(scores[first])
        accepted=bool(query.strip()) and score>=self.limit and score-second>=self.margin
        fallback={"fr":"Je ne trouve pas de réponse fiable. Contactez le support.",
                  "en":"I could not confirm an answer. Please contact support."}
        return dict(article=article["id"] if accepted else None,score=round(score,4),
                    answer=article[language] if accepted else fallback[language])


def analyze(data):
    desk=HelpDesk(data)
    answers=[desk.answer(r["query"],r["language"]) for r in data["evaluation"]]
    correct=sum(a["article"]==r["expected"] for a,r in zip(answers,data["evaluation"]))
    return {"correct":correct,"total":len(answers),"answers":answers}

def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, nargs="?", default=Path(__file__).with_name("example.json"))
    parser.add_argument("-o", "--output", type=Path)
    args = parser.parse_args()
    try:
        payload = json.loads(args.input.read_text(encoding="utf-8"))
        report = analyze(payload)
        output = json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False)
        if args.output:
            args.output.write_text(output + "\n", encoding="utf-8")
        else:
            print(output)
    except (ValueError, KeyError, TypeError, OSError, IndexError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
