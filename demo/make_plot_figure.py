"""Regenerate figs/neg_session.png: a buyer and a seller negotiate price, quantity and delivery date in NegMAS."""
import random
from negmas import SAOMechanism, make_issue
from negmas.preferences import LinearAdditiveUtilityFunction as U
from negmas.sao import AspirationNegotiator

random.seed(1)
issues = [make_issue(10, "price"), make_issue(10, "quantity"), make_issue(["today", "tomorrow", "next week"], "delivery")]
m = SAOMechanism(issues=issues, n_steps=60)
buyer, seller = U.random(issues=issues, reserved_value=(0.1, 0.3)), U.random(issues=issues, reserved_value=(0.1, 0.3))
m.add(AspirationNegotiator(name="buyer"), ufun=buyer)
m.add(AspirationNegotiator(name="seller"), ufun=seller)
s = m.run()
print("agreement", s.agreement, "steps", s.step)
off = {k: False for k in ["show_pareto_distance", "show_nash_distance", "show_kalai_distance", "show_ks_distance",
       "show_max_welfare_distance", "show_max_relative_welfare_distance", "show_end_reason", "show_last_negotiator",
       "show_annotations", "show_total_time", "show_relative_time", "show_n_steps"]}
m.plot(save_fig=True, path="../figs", fig_name="neg_session.png", show=False, **off)
