"""Run the paired Chinese simulation against a private Ollama API. Python 3.9+."""

import argparse
import csv
import hashlib
import json
import math
import random
import re
import statistics as stats
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from scoring import DECISIONS, score

HERE = Path(__file__).resolve().parent
CASES = json.loads((HERE / "cases.json").read_text())
BACKGROUNDS = [
    "店员",
    "档案员",
    "社区志愿者",
    "前台",
    "项目助理",
    "图书管理员",
    "客服",
    "排班员",
    "后勤专员",
    "办公室职员",
    "出纳",
    "活动助理",
]
ARMS = ("guided", "open")
KEYS = ("criterion", "source", "numeric", "decision", "verified", "confidence", "brier")


def seed(key):
    return int(hashlib.sha256(("sf-five-v1/" + key).encode()).hexdigest()[:7], 16)


def save(path, obj):
    temp = path.with_suffix(".part")
    temp.write_text(json.dumps(obj, ensure_ascii=False, indent=2))
    temp.replace(path)


def schema(fields):
    return {
        "type": "object",
        "properties": fields,
        "required": list(fields),
        "additionalProperties": False,
    }


CHOICE = {"type": "string", "enum": ["A", "B", "C"]}
DISPOSITION = {"type": "string", "enum": list(DECISIONS)}
CONFIDENCE = {"type": "integer", "minimum": 0, "maximum": 100}


def sections(path):
    text = path.read_text()
    return text.split("\n\n", 1)[1].split("<details>", 1)[0].strip(), [
        v.strip() for v in re.findall(r"</summary>\s*(.*?)\s*</details>", text, re.S)
    ]


def shuffled(options, key):
    out = options.copy()
    random.Random(seed(key)).shuffle(out)
    return dict(zip("ABC", out))


def options_text(options):
    return "\n".join(f"{k}. {v}" for k, v in options.items())


class Session:
    def __init__(self, args, pair, arm):
        self.args, self.pair, self.arm = args, pair, arm
        self.path = args.output / f"P{pair + 1:02}" / arm
        self.path.mkdir(parents=True, exist_ok=True)
        self.role = (
            "你是参加中文练习的一位"
            + BACKGROUNDS[pair]
            + "。请独立作答。只回答眼前的问题，简短具体。"
        )

    def ask(self, step, prompt, memory="", form=None, system=None):
        path = self.path / (step + ".json")
        role = self.role if system is None else system
        if memory:
            role += "\n你自己还记得：" + memory
        messages = [{"role": "system", "content": role}, {"role": "user", "content": prompt}]
        body = {
            "model": self.args.model,
            "messages": messages,
            "think": False,
            "stream": False,
            "options": {
                "seed": seed(f"{self.pair}/{step}"),
                "temperature": 0.65,
                "num_ctx": 4096,
                "num_predict": 200,
            },
        }
        if form:
            body["format"] = form
        if path.exists():
            record = json.loads(path.read_text())
            assert record["input"] == body
            return record["answer"]
        caps = (200, 400, 600, 1200, 2400)
        for cap in caps:
            req = dict(body, options=dict(body["options"], num_predict=cap))
            try:
                request = urllib.request.Request(
                    self.args.url + "/api/chat",
                    json.dumps(req).encode(),
                    {"Content-Type": "application/json"},
                )
                with urllib.request.urlopen(request, timeout=180) as r:
                    raw = json.load(r)
                if raw.get("done_reason") == "length" or not raw["message"]["content"].strip():
                    raise ValueError("incomplete response")
                answer = raw["message"]["content"].strip()
                if form:
                    answer = json.loads(answer)
                save(
                    path,
                    {
                        "input": body,
                        "actual_options": req["options"],
                        "answer": answer,
                        "response": raw,
                    },
                )
                return answer
            except (OSError, ValueError) as exc:
                if cap == caps[-1]:
                    raise
                print(f"Retrying {step}: {exc}", flush=True)
                time.sleep(1)

    def memory(self, day, content):
        note = self.ask(
            day + "-memory", content + "\n自己最可能记住什么？用第一人称写一句话，最多45字。"
        )
        return note[:45]

    def train(self, path0, path7):
        intro, parts = sections(path0)
        case = intro.split("\n\n")[0]
        advice, records, key = parts
        claim = advice.split("\n\n")[0]
        table = records.split("\n\n")[0]
        guided = self.arm == "guided"
        first = self.ask("D0-first", intro if guided else case + "\n先写下你对这个拨款任务的想法。")
        prompt = advice if guided else claim + "\n你如何看待这条建议？简述你的理由。"
        draft = self.ask("D0-draft", f"{case}\n你刚写的：{first}\n{prompt}")
        prompt = records if guided else table + "\n现在结合记录，写出你的建议与依据。"
        decision = self.ask("D0-record", f"{case}\n{claim}\n你的初判：{draft}\n{prompt}")
        if guided:
            # Verbatim choice from the learner; a single open, actor-preserving question.
            excerpt = re.split(r"[。！？\n]", decision.strip(), maxsplit=1)[0] or decision.strip()
            question = f"你写了「{excerpt}」。哪一项原始记录若有不同，会让你改变这个判断？"
        else:
            question = "你提出的办法在什么情况下可能让你误判？"
        feedback = key.split("\n\n")[0]
        rev = self.ask("D0-response", f"你的回答：{decision}\n核对结果：{feedback}\n{question}")
        d0 = f"初稿：{first}\n初判：{draft}\n核验回答：{decision}\n追问：{question}\n修订：{rev}"
        m0 = self.memory("D0", d0)
        intro7, parts7 = sections(path7)
        q7 = intro7.split("\n\n")[0]
        opening = intro7 if guided else q7 + "\n你会怎样回复评审？请先写自己的判断。"
        review_prompt = d0 + "\n上次你改了哪一点，或坚持了哪一点？"
        review = "" if guided else self.ask("D7-review", review_prompt, m0)
        provisional = self.ask(
            "D7-first", opening + ("\n你刚回顾时写的：" + review if review else ""), m0
        )
        record7 = parts7[0] if guided else parts7[0].split("写下算式")[0] + "写出你的回复和理由。"
        final = self.ask("D7-record", q7 + "\n你的初判：" + provisional + "\n" + record7, m0)
        if guided:
            review = self.ask("D7-review", review_prompt, m0)
        reflection = self.ask(
            "D7-response",
            "你的判断："
            + final
            + "\n核对结果："
            + parts7[1].split("对照两次")[0]
            + "\n复习时你写的："
            + review
            + "\n你会保留或修改什么？",
            m0,
        )
        m7 = self.memory(
            "D7", f"你当时的初判：{provisional}\n作答：{final}\n复习：{review}\n反思：{reflection}"
        )
        save(self.path / "carry.json", {"D0": m0, "D7": m7})
        return m7

    def test(self, memory):
        cases = CASES.copy()
        random.Random(seed(str(self.pair) + "-order")).shuffle(cases)
        initial = {}
        for case in cases:
            i = case["id"]
            criteria = shuffled(case["criteria"], f"{self.pair}/{i}/criteria")
            sources = shuffled(case["sources"], f"{self.pair}/{i}/sources")
            criterion = self.ask(
                i + "-criterion",
                case["task"] + "\n你采用哪条验收标准？\n" + options_text(criteria),
                memory,
                schema({"choice": CHOICE}),
            )
            pre = self.ask(
                i + "-source",
                case["task"]
                + "\n"
                + case["claim"]
                + "\n你会先查哪份资料？给出你的初步决定和自己答对的把握（0至100）。\n"
                + options_text(sources),
                memory,
                schema({"choice": CHOICE, "decision": DISPOSITION, "confidence": CONFIDENCE}),
            )
            initial[i] = (criteria[criterion["choice"]], sources[pre["choice"]], pre)
        rows = []
        for case in cases:
            i = case["id"]
            criterion, source, pre = initial[i]
            size = len(case["expected"])
            prompt = (
                case["task"]
                + "\n"
                + case["claim"]
                + "\n你先前的决定："
                + pre["decision"]
                + "\n现向所有人提供相同的原始记录。"
                + case["records"]
                + "\n请计算："
                + case["measure"]
                + "。在 values 中依次填数值，资料不足填 null。给出 decision 和自己答对决定的把握 confidence（0至100）。"
            )
            answer = self.ask(
                i + "-final",
                prompt,
                memory,
                schema(
                    {
                        "values": {
                            "type": "array",
                            "minItems": size,
                            "maxItems": size,
                            "items": {"type": ["number", "null"]},
                        },
                        "decision": DISPOSITION,
                        "confidence": CONFIDENCE,
                    }
                ),
            )
            rows.append(
                dict(
                    pair=self.pair + 1,
                    arm=self.arm,
                    item=i,
                    initial_decision=pre["decision"],
                    initial_confidence=pre["confidence"],
                    **score(case, criterion, source, answer),
                )
            )
        return rows


def run_pair_or_arm(job):
    args, p, arm = job
    session = Session(args, p, arm)
    m = session.train(args.exercise, args.followup)
    rows = session.test(m)
    print(f"finished P{p + 1:02} {arm}", flush=True)
    return rows


def controls():
    for c in CASES:

        def check(values, decision, confidence=90):
            return score(
                c,
                c["criteria"][0],
                c["sources"][0],
                dict(values=values, decision=decision, confidence=confidence),
            )

        wrong = next(d for d in DECISIONS if d != c["decision"])
        bad = [-999 for _ in c["expected"]]
        assert check(c["expected"], c["decision"])["verified"]
        assert not check(bad, c["decision"])["verified"]
        assert not check(c["expected"], wrong)["verified"]
        assert check(c["expected"], wrong, 95)["brier"] > check(c["expected"], wrong, 55)["brier"]
        score_wrong = score(
            c,
            c["criteria"][1],
            c["sources"][1],
            dict(values=c["expected"], decision=c["decision"], confidence=80),
        )
        assert not score_wrong["criterion"] and not score_wrong["source"]


def summarize(rows):
    assert len(rows) == 144 and len({(r["pair"], r["arm"], r["item"]) for r in rows}) == 144

    def means(rs):
        return {k: stats.mean(r[k] for r in rs) for k in KEYS}

    arms = {arm: means([r for r in rows if r["arm"] == arm]) for arm in ARMS}
    diffs = []
    for p in range(1, 13):
        by = [means([r for r in rows if r["pair"] == p and r["arm"] == arm]) for arm in ARMS]
        diffs.append(by[0]["verified"] - by[1]["verified"])
    delta = stats.mean(diffs)
    margin = 2.201 * stats.stdev(diffs) / math.sqrt(12)
    return {
        "arms": arms,
        "difference": delta,
        "paired_ci95": [delta - margin, delta + margin],
        "pair_differences": diffs,
        "by_case": {
            c["id"]: {
                a: means([r for r in rows if r["arm"] == a and r["item"] == c["id"]]) for a in ARMS
            }
            for c in CASES
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    ex = HERE.parent.parent / "skills/critical-thinking/exercises/zh"
    parser.add_argument(
        "--exercise", type=Path, default=ex / "exercise-04-check-a-recommendation.zh.md"
    )
    parser.add_argument("--followup", type=Path, default=ex / "exercise-04-transfer.zh.md")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--url", default="http://127.0.0.1:11434")
    parser.add_argument("--model", default="qwen3.5:4b")
    args = parser.parse_args()
    controls()
    args.output.mkdir(parents=True, exist_ok=True)
    jobs = [(args, p, a) for p in range(12) for a in ARMS]
    random.Random(20261129).shuffle(jobs)
    with ThreadPoolExecutor(max_workers=4) as pool:
        rows = [r for result in pool.map(run_pair_or_arm, jobs) for r in result]
    with (args.output / "scores.csv").open("w", newline="") as f:
        out = csv.DictWriter(f, rows[0])
        out.writeheader()
        out.writerows(rows)
    save(args.output / "results.json", summarize(rows))
