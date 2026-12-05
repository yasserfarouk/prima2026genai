"""PRIMA 2026 tutorial: four ways to combine an LLM with a negotiation strategy, in negmas-llm.

Models run on Ollama Cloud (set OLLAMA_API_KEY); set DEMO_MODEL to try another model.
Run them:          python run_demo.py            (or: python run_demo.py TalkingBoulware)
Play one in HANI2: hani2 --opponents file:negotiators.TalkingBoulware --no-assistant
"""
import os

from negmas.gb import BoulwareTBNegotiator
from negmas.gb.components.acceptance import ACNext
from negmas.gb.components.offering import TimeBasedOfferingPolicy
from negmas_llm import OllamaNegotiator
from negmas_llm.meta import LLMMetaNegotiator
from negmas_llm.pablove import PABLOveNegotiator

MODEL = os.environ.get("DEMO_MODEL", "gemma4:31b")  # any Ollama Cloud (or litellm) model
CLOUD = dict(api_base="https://ollama.com", api_key=os.environ.get("OLLAMA_API_KEY"))


class PureLLM(OllamaNegotiator):
    """Mode 1 - pure LLM: the LLM reads the state and writes offer, decision and text."""

    def __init__(self, **kwargs):
        super().__init__(model=MODEL, use_ufun_tools=False, **kwargs)


class TalkingBoulware(LLMMetaNegotiator):
    """Mode 2 - LLM as I/O device: Boulware decides every offer, the LLM only talks."""

    def __init__(self, **kwargs):
        super().__init__(base_negotiator=BoulwareTBNegotiator(),
                         provider="ollama", model=MODEL, **CLOUD, **kwargs)


class ToolUsingLLM(OllamaNegotiator):
    """Mode 3 - LLM as strategist: the LLM decides, calling its utility function as tools."""

    def __init__(self, **kwargs):
        super().__init__(model=MODEL, use_ufun_tools=True, **kwargs)


class Narrator(PABLOveNegotiator):
    """PABLO-ve: classical Bidding + Acceptance, LLM Perception + Language."""

    def __init__(self, **kwargs):
        llm = dict(provider="ollama", model=MODEL, **CLOUD)
        offer = TimeBasedOfferingPolicy()                    # B: time-based concession
        super().__init__(offering=offer, acceptance=ACNext(offer),   # A: accept if >= my next offer
                         perception="LLMPerception", perception_params=llm,   # P: read the partner
                         language="LLMLanguage", language_params=llm,         # L: write the message
                         **kwargs)
