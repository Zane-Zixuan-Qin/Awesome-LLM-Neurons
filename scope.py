import re
import unicodedata


def words(pattern):
    return re.compile(r"\b(?:" + pattern + r")\b", re.I).search


LANGUAGE = words(
    r"(?:[a-z]*llms?|[a-z]*vlms?|plms?|[a-z]*gpts?\d*|language (?:models?|modeling|modelling)|"
    r"vision language|language vision|multimodal (?:large )?models?|text transformers?|"
    r"machine translation|masked language|language transformers?|llama\d*|qwen\d*|gemma\d*|"
    r"mistral|deepseek|gpt [2345]|bert|roberta|pythia|large reasoning models?|code models?|opencoder)"
)
UNIT = words(r"(?:super|sub)?neurons?|neuronal")
FFN = words(r"ffns?|mlps?|feed ?forward (?:networks?|layers?|blocks?|modules?|projections?)|down proj(?:ection)?")
MECHANISM = words(
    r"(?:massive|outlier|extreme|enormous|high magnitude|sparse) activations?|"
    r"activation (?:outliers?|spikes?|sparsity|magnitudes?|patterns?|steering)|"
    r"outlier (?:dimensions?|features?|channels?|activations?)|super weights?|sparse activations?"
)
ANALYSIS = words(
    r"ablati\w*|spars\w*|prun\w*|circuit\w*|localiz\w*|localis\w*|dissect\w*|"
    r"interpretab\w*|(?:causal|activation) (?:tracing|patching|intervention)|steer\w*|"
    r"knowledge (?:storage|editing|localization)|memoriz\w*|functional (?:roles?|speciali\w*)|"
    r"polysemantic\w*|monosemantic\w*|outliers?|superposition|attribution|disentangl\w*|"
    r"activation (?:outliers?|sparsity|spikes?)|(?:importance|sensitivity) (?:score|metric|ranking)s?"
)
OUTLIER = words(r"super weights?|massive activations?|activation (?:outliers?|spikes?|sparsity)|outlier (?:features?|dimensions?|channels?|activations?)")
BIO = words(r"eeg|fmri|neural recordings?|cortical|biological neurons?|connectome|brain activit\w*|biological neural|neural signals?|mouse brain|cell types?|ecog|calcium imaging|brain decoding")
BIOMEDICAL = words(r"motor neuron|single cell|neuronal recordings?|neural population decoding|brain computer interfaces?|neurodegenerative|in vivo|cell transcriptomics")
CONTEXT = words(r"transformers?|moe|mixture of experts|autoregressive|in context learning|pretrained models?|nlp")
FFN_STUDY = words(r"importance|contributions?|geometry|memory|expressivity|spectral|suppression|suppressing|tracing|nonlinearity|functional|coupling|decompos\w*|compression|activat\w*|linear\w*|recoverability|neuro\w*|sensitivity|representation\w*|mechanism\w*")
SPECIFIC = words(r"(?:llm|mlp|ffn|critical|knowledge|language specific|artificial|transformer|safety|reasoning|multimodal|task specific|individual) neurons?|neuron (?:ablation|pruning|editing|activation|localization|steering)|neurons? (?:of|in|within) (?:an? |the )?(?:llms?|transformers?|large language models?|mlps?)")
LESION = words(r"lesioning|lesioned language models?|lesioned multimodal language models?|scoped lesions|aphasia informed lesions|language impairment as a lens")
INFRA = words(r"disaggregat\w*|offload\w*|activation swapping|hardware reservoir")
SPIKES = words(r"spiking|snn|neuromorphic")
TOPICS = {
    "Critical neurons": words(r"critical neurons?|important neurons?|essential neurons?|key neurons?|neuron importance|super neurons?|vital neurons?|pivotal neurons?|indispensable neurons?"),
    "Ablation & robustness": words(r"ablat\w*|lesion\w*|masking neurons?|neuron masking|critical neurons?|language impairment|collapse|vulnerab\w*|robustness"),
    "Knowledge & editing": words(r"knowledge|factual|facts|fact retrieval|memori[sz]\w*|unlearning|model editing|hallucinat\w*"),
    "Multilinguality": words(r"multilingual\w*|cross lingual|bilingual|language specific|language selective|machine translation"),
    "Safety & alignment": words(r"safety(?! critical applications)|refusal|toxic\w*|unsafe|jailbreak\w*|backdoor\w*|privacy|(?:social|gender|racial|political) bias|harmful\w*|(?:value|preference|model|instruction|human) alignment|trojans?"),
    "Multimodal models": words(r"vision language|language vision|multimodal|multi modal|vlms?|mllms?|lvlms?|llava|audio language"),
    "Reasoning & skills": words(r"reasoning|arithmet\w*|math(?:ematical)?|chain of thought|syntactic|syntax|programming|code generation|task specific"),
    "Pruning & sparsity": words(r"prun\w*|spars\w*|quantiz\w*|model compression|inference efficiency|low bit"),
    "Activation outliers": OUTLIER,
    "MLP & FFN mechanisms": FFN,
    "Localization & steering": words(r"locali[sz]\w*|steer\w*|attribution|identifying|intervention\w*|activation patching|causal tracing|causal identification|controll?ing|modulat\w*"),
    "Neuron representations": words(r"polysemantic\w*|monosemantic\w*|disentangl\w*|representations?|superposition|selectivity|speciali[zs]ation"),
}


def normalize(text):
    return re.sub(r"[^a-z0-9]+", " ", unicodedata.normalize("NFKC", text).lower())


def classify(title, abstract, categories):
    heading = normalize(title)
    text = heading + " " + normalize(abstract)
    if BIOMEDICAL(text) and not SPECIFIC(text):
        return []
    if INFRA(heading) and not UNIT(text):
        return []
    if SPIKES(heading) and not LANGUAGE(heading) and not SPECIFIC(text):
        return []
    if not LANGUAGE(text) and not ("cs.CL" in categories and CONTEXT(text)):
        return []
    if BIO(text) and not (SPECIFIC(text) or UNIT(heading) and LANGUAGE(heading)):
        return []
    if not (UNIT(text) or OUTLIER(text) or LESION(text) or "sparse activation" in heading
            or FFN(text) and (ANALYSIS(text) or MECHANISM(text))
            or FFN(heading) and FFN_STUDY(text)):
        return []
    matches = [name for name, pattern in TOPICS.items() if pattern(text)]
    matches.sort(key=lambda name: not TOPICS[name](heading))
    return matches[:5] or ["Neuron representations"]
