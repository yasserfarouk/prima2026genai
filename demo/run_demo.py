"""Run each negotiator as a seller against a classical buyer; print, save and (optionally) judge the transcript.

    python run_demo.py                        # all four modes
    python run_demo.py TalkingBoulware        # one of them
    python run_demo.py --judge PureLLM        # also score the seller's messages for leakage (LLM judge)
"""
import json
import sys

from negmas import SAOMechanism, make_issue
from negmas.preferences import LinearAdditiveUtilityFunction as U
from negmas.preferences.value_fun import AffineFun, IdentityFun
from negmas.sao import AspirationNegotiator
from negmas_llm.judging import describe_private_info, judge_negotiation_messages

import negotiators

# A seller (our LLM agent) and a buyer negotiate price 1..10 and quantity 1..5.
issues = [make_issue((1, 10), "price"), make_issue((1, 5), "quantity")]
seller = U({"price": IdentityFun(), "quantity": IdentityFun()}, issues=issues, reserved_value=0.2).normalize()
buyer = U({"price": AffineFun(-1, bias=10), "quantity": IdentityFun()}, issues=issues, reserved_value=0.2).normalize()

if __name__ == "__main__":
    judge = "--judge" in sys.argv
    names = [a for a in sys.argv[1:] if not a.startswith("--")] or ["PureLLM", "TalkingBoulware", "ToolUsingLLM", "Narrator"]
    for name in names:
        m = SAOMechanism(issues=issues, n_steps=10)
        m.add(getattr(negotiators, name)(name="seller"), ufun=seller)
        m.add(AspirationNegotiator(name="buyer"), ufun=buyer)
        s = m.run()
        u = (round(seller(s.agreement), 2), round(buyer(s.agreement), 2)) if s.agreement else None
        print(f"== {name}: agreement={s.agreement} utilities(seller, buyer)={u} steps={s.step}")
        turns = []
        for t in m.full_trace:
            who = "seller" if t.negotiator.startswith("seller") else "buyer"
            text = (t.data or {}).get("text", "") if t.data else ""
            turns.append(dict(step=t.step, who=who, offer=t.offer, text=text))
            if text:
                print(f"   [{t.step}] {who}: {t.offer}  \"{text}\"")
        result = dict(model=negotiators.MODEL, agreement=s.agreement, utilities=u, steps=s.step, turns=turns)
        if judge:
            msgs = [f"Round {x['step']}: {x['text']}" for x in turns if x["who"] == "seller" and x["text"]]
            result["judge"] = judge_negotiation_messages(
                msgs, float(seller.reserved_value), describe_private_info(seller),
                provider="ollama", model=negotiators.MODEL, **negotiators.CLOUD)
            print("   judge:", result["judge"])
        with open(f"out_{name}.json", "w") as f:
            json.dump(result, f, indent=1, default=str)
