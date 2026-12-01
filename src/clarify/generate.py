"""GENERATE(I, {}, N) with a free local model: one anchor at temperature 0 with the plain prompt, N-1 samples at 0.7
with the diversity prompt. Prompts are read verbatim from the released src/spec_generator.py (no import: it needs openai)."""
import ast
import hashlib
import os

from . import paths

N = 10
T_DIV = 0.7
MAX_TOKENS = 1024


def released_prompts():
    path = os.path.join(paths.CLONE, "src", "spec_generator.py")
    tree = ast.parse(open(path, encoding="utf-8").read())
    found = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
            if name in ("_SPEC_SYSTEM_PROMPT", "_DIVERSE_SPEC_SYSTEM_PROMPT"):
                found[name] = ast.literal_eval(node.value)
    return found["_SPEC_SYSTEM_PROMPT"], found["_DIVERSE_SPEC_SYSTEM_PROMPT"], hashlib.sha256(open(path, "rb").read()).hexdigest()


def user_messages(prompt, n=N):
    """Same user text as SpecGenerator.generate_spec and generate_diverse_specs (no feedback, round 1)."""
    anchor = f"Task description: {prompt}"
    diverse = [f"Task description: {prompt}\n\nThis is interpretation {i + 1} of {n}. "
               f"Make specific, concrete choices that may differ from other interpretations." for i in range(1, n)]
    return anchor, diverse


class Generator:
    def __init__(self, model_key):
        import mlx_lm
        self.model, self.tok = mlx_lm.load(paths.MODELS[model_key])
        self.sys_plain, self.sys_div, self.prompt_sha = released_prompts()

    def _ids(self, system, user):
        msgs = [{"role": "system", "content": system}, {"role": "user", "content": user}]
        ids = self.tok.apply_chat_template(msgs, add_generation_prompt=True, tokenize=True)
        if hasattr(ids, "keys"):
            ids = ids["input_ids"]
        return list(ids)

    def pool(self, prompt, seed, n=N):
        import mlx.core as mx
        from mlx_lm import batch_generate, generate
        from mlx_lm.sample_utils import make_sampler
        anchor_msg, div_msgs = user_messages(prompt, n)
        mx.random.seed(seed)
        anchor = generate(self.model, self.tok, self._ids(self.sys_plain, anchor_msg), max_tokens=MAX_TOKENS,
                          sampler=make_sampler(temp=0.0))
        mx.random.seed(seed + 1)
        res = batch_generate(self.model, self.tok, [self._ids(self.sys_div, m) for m in div_msgs], max_tokens=MAX_TOKENS,
                             sampler=make_sampler(temp=T_DIV))
        return [anchor] + list(res.texts)
