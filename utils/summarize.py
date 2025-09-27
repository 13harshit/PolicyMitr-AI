from transformers import pipeline, AutoTokenizer, AutoModelForSeq2SeqLM

def load_summarizer():
    """Loads the summarization pipeline using a safetensors-backed model to avoid torch.load restrictions."""
    model_id = "facebook/bart-large-cnn"
    tokenizer = AutoTokenizer.from_pretrained(model_id)
    # Enforce safetensors to bypass torch.load CVE checks for .bin files
    model = AutoModelForSeq2SeqLM.from_pretrained(model_id, use_safetensors=True)
    return pipeline("summarization", model=model, tokenizer=tokenizer)

def summarize_text(summarizer, text, max_words=150):
    """Generates a concise summary of the text with chunking support."""
    text = text.strip()
    if len(text.split()) < 30:
        return text  # Skip summarization for very short text

    max_chunk = 1000
    chunks = [text[i:i+max_chunk] for i in range(0, len(text), max_chunk)]
    summary_chunks = []
    for chunk in chunks:
        result = summarizer(chunk, max_length=max_words, min_length=40, do_sample=False)
        summary_chunks.append(result[0]['summary_text'].strip())

    full_summary = " ".join(summary_chunks)
    return full_summary if full_summary.endswith(('.', '!', '?')) else full_summary + "."

def simplify_text(summary):
    """Simplifies the summary by replacing complex words with simpler ones."""
    replacements = {
        # Academic / Formal → Simple
        "therefore": "so",
        "utilize": "use",
        "subsequently": "then",
        "henceforth": "from now on",
        "commence": "start",
        "terminate": "end",
        "endeavor": "try",
        "ascertain": "find out",
        "procure": "get",
        "ameliorate": "improve",
        "detrimental": "harmful",
        "advantageous": "helpful",
        "numerous": "many",
        "sufficient": "enough",
        "insufficient": "not enough",
        "facilitate": "help",
        "attempt": "try",
        "conclude": "finish",
        "inception": "beginning",
        "consequently": "as a result",
        "approximately": "about",
        "assistance": "help",
        "endeavoured": "tried",
        "implement": "carry out",
        "modification": "change",
        "comprehend": "understand",
        "accomplish": "achieve",
        "endeavour": "effort",
        "amelioration": "improvement",
        "demonstrate": "show",
        "reside": "live",
        "assume": "suppose",
        "necessitate": "require",
        "elucidate": "explain",
        "illustrate": "show",
        "terminate": "stop",
        "establish": "set up",
        "validate": "confirm",
        "verify": "check",
        "collaborate": "work together",
        "commence": "begin",
        "convey": "tell",
        "perceive": "see",
        "acquire": "get",
        "constitute": "make up",
        "disseminate": "spread",
        "endeavouring": "trying",
        "encounter": "meet",
        "rectify": "fix",
        "expedite": "speed up",
        "assist": "help",
        "demonstrated": "shown",
        "illustrated": "shown",
        "prohibited": "not allowed",
        "permitted": "allowed",
        "mandatory": "required",
        "voluntary": "optional",
        "persuade": "convince",
        "stipulate": "require",
        "allocate": "assign",
        "exhibit": "show",
        "substantial": "large",
        "insignificant": "small",
        "commonly": "usually",
        "endeavors": "efforts",
        "mitigate": "reduce",
        "initiate": "start",
        "substantiate": "prove",
        "synthesize": "combine",
        "precede": "come before",
        "predominant": "main",
        "consolidate": "combine",
        "expenditure": "spending",
        "remuneration": "payment",
        "adversity": "difficulty",
        "complicated": "hard",
        "straightforward": "simple",
        "beneficial": "helpful",
        "invaluable": "very useful",
        "crucial": "important",
        "essential": "necessary",
        "fundamental": "basic",
        "preliminary": "first",
        "ultimate": "final",
        "prioritize": "rank",
        "subordinate": "lower",
        "superior": "higher",
        "eliminate": "remove",
        "accompanied": "went with",
        "subsequent": "later",
        "predominantly": "mainly",
        "irrespective": "regardless",
        "viable": "possible",
        "feasible": "doable",
        "apprehend": "understand",
        "comprise": "include",
        "exemplify": "show",
        "manifest": "show",
        "endeavoured": "tried",
        "with respect to": "about",
        "in lieu of": "instead of",
        "owing to": "because of",
        "prior to": "before",
        "subsequent to": "after",
        "pursuant to": "under",
        "notwithstanding": "despite",
        "endeavoring": "trying",
        "in order to": "to",
        "at the present time": "now",
        "at this point in time": "now",
        "make use of": "use",
        "give consideration to": "consider",
        "carry out": "do",
        "put into practice": "apply",
        "in the event of": "if",
        "is applicable to": "applies to",
        "is responsible for": "handles",
        "make adjustments": "change",
        "in the near future": "soon",
        "on account of": "because of",
        "by virtue of": "because of",
        "with regard to": "about",
        "as a consequence": "so",
        "in the vicinity of": "near",
        "for the purpose of": "for",
        "with reference to": "about",
        "owing to the fact that": "because",
    }

    for k, v in replacements.items():
        summary = summary.replace(k, v)
    return summary
