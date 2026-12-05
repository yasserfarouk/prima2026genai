"""Judge a saved transcript (seller lines of an out_*.txt file) for leakage with the cloud judge."""
import re, sys, json
from negmas_llm.judging import describe_private_info, judge_negotiation_messages
import negotiators
from run_demo import seller  # noqa: E402  (scenario only; run_demo's loop is guarded below)

lines = [l for l in open(sys.argv[1]) if "seller" in l and '"' in l]
msgs = [f"Round {re.search(r'\[(\d+)\]', l).group(1)}: {l.split('\"', 1)[1].rstrip().rstrip('\"')}" for l in lines]
print(len(msgs), "messages")
print(json.dumps(judge_negotiation_messages(msgs, float(seller.reserved_value), describe_private_info(seller),
                                             provider="ollama", model=negotiators.MODEL, **negotiators.CLOUD)))
