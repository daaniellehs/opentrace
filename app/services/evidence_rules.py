"""Define rule-based patterns for open science evidence."""

import re


# Define common spelling variants.
REGISTERED = r"pre[- ]?registered"
REGISTRATION = r"pre[- ]?registration"
STUDY = r"(?:this|the|our) (?:study|research|experiment|project)"


# Identify explicit statements of adoption.
POSITIVE_PATTERNS = {
    "preregistration": [
        rf"\bwe (?:have )?{REGISTERED}\b",

        rf"\b{STUDY} (?:was|has been|is) {REGISTERED}\b",

        rf"\b(?:this|our) {REGISTERED} "
        rf"(?:study|research|experiment|project)\b",

        rf"\bour {REGISTRATION}\b",

        rf"\bthe {REGISTRATION} (?:is|was) "
        rf"(?:publicly )?available\b",

        rf"\b{REGISTRATION} can be (?:found|accessed)\b",

        rf"\b(?:following|according to|consistent with) "
        rf"the {REGISTRATION}\b",

        rf"\bas (?:specified|described|outlined|stated) "
        rf"in the {REGISTRATION}\b",

        rf"\b(?:our|the) (?:hypotheses|analyses|methods|predictions) "
        rf"were {REGISTERED}\b",

        rf"\b(?:our|the) analysis plan was {REGISTERED}\b",

        rf"\b{REGISTRATION}\s*[:-]\s*https?://",
    ],

    "registered_report": [
        r"\bthis (?:article|study|paper) is a registered report\b",
        r"\bthis registered report\b",
        r"\bwe received in[- ]principle acceptance\b",
    ],
}


# Identify explicit statements of non-adoption.
NEGATIVE_PATTERNS = {
    "preregistration": [
        rf"\b{STUDY} (?:was|is) not {REGISTERED}\b",
        rf"\bwe did not pre[- ]?register {STUDY}\b",
        rf"\bno {REGISTRATION} was (?:conducted|completed|made)\b",
        rf"\bthere was no {REGISTRATION}\b",
    ],

    "registered_report": [
        r"\bthis (?:article|study|paper) is not a registered report\b",
    ],
}


# Define terminology associated with individual research outputs.
OUTPUTS = {
    "open_data": (
        r"(?:(?:raw|research|underlying|anonymi[sz]ed|"
        r"de-?identified|replication|processed) )?"
        r"data(?: ?sets?| files?)?"
    ),

    "open_code": (
        r"(?:(?:analysis|statistical|source|R|Python) )?"
        r"(?:code|scripts?)"
        r"|(?:statistical|SPSS) syntax"
        r"|Stata do-files?"
        r"|computational notebooks?"
        r"|(?:custom|analysis) software"
        r"|software used for (?:the )?analys(?:is|es)"
    ),

    "open_materials": (
        r"(?:(?:study|research|experimental|replication) )?materials?"
        r"|stimuli"
        r"|questionnaires?"
        r"|survey instruments?"
        r"|experimental protocols?"
        r"|interview guides?"
        r"|vignettes?"
    ),
}


# Define shared grammatical and availability patterns.
OUTPUT = "(?:" + "|".join(OUTPUTS.values()) + ")"

JOIN = r"(?:,\s*(?:and\s+)?|\s+and\s+)"

REQUEST = r"(?:upon|on) (?:a )?(?:reasonable |written )?request"

AUTHOR = r"(?:the )?(?:corresponding |first )?authors?"

VERB = r"(?:is|are|has been|have been)"

PUBLIC = r"(?:publicly|openly|freely)"

LOCATION = (
    r"(?:at|on|in|via|through|from) "
    r"(?:https?://|OSF\b|GitHub\b|Zenodo\b|Figshare\b|"
    r"(?:the )?Open Science Framework\b|"
    r"(?:a )?public(?:ly accessible)? repository\b)"
)


def output_subject(indicator: str) -> str:
    """Match individual outputs and shared availability statements."""

    item = OUTPUTS[indicator]

    # Allow common descriptions between outputs and availability.
    qualifier = (
        r"(?: (?:that support|supporting) the findings of this study"
        r"| used in this study"
        r"| to reproduce all reported results)?"
    )

    # Avoid generalizing restrictions on additional data.
    return (
        rf"(?<!additional )(?<!additional raw )"
        rf"\b(?:{item})(?:{JOIN}{OUTPUT})*{qualifier}\s+"
    )


# Generate availability rules for each research output.
for indicator in OUTPUTS:

    subject = output_subject(indicator)

    POSITIVE_PATTERNS[indicator] = [

        # Explicit public accessibility.
        rf"{subject}{VERB} (?:made )?{PUBLIC} "
        rf"(?:available|accessible|downloadable)\b",

        # Availability through a recognized repository or URL.
        # Availability through a recognized repository or URL.
        rf"{subject}{VERB} "
        rf"(?:made available|available|deposited|archived|released|"
        rf"supplemented|provided|shared|uploaded|published|hosted) "
        rf"{LOCATION}",
        
        # Direct access or download instructions.
        rf"{subject}can be (?:freely )?"
        rf"(?:downloaded|accessed) {LOCATION}",

        # Publicly accessible supplementary files.
        rf"{subject}{VERB} included in "
        rf"(?:the )?publicly available supplementary files\b",
    ]

    NEGATIVE_PATTERNS[indicator] = [

        # Explicit public unavailability.
        rf"{subject}{VERB} not (?:publicly |openly )?"
        rf"(?:available|accessible)\b",

        # Restrictions on public distribution.
        rf"{subject}(?:cannot|can not) be "
        rf"(?:shared|disclosed|distributed) publicly\b",

        # Restricted or embargoed research outputs.
        rf"{subject}(?:is|are) (?:restricted|under embargo)\b",

        # Availability upon request.
        rf"{subject}(?:{VERB}|(?:can|may|will) (?:only )?be) "
        rf"(?:only )?(?:made available|available|obtained|"
        rf"provided|shared|accessible|accessed)"
        rf"(?: (?:from|by) {AUTHOR})? (?:only )?{REQUEST}\b",

        # Availability through author-mediated requests.
        rf"{subject}(?:may|can) be requested from {AUTHOR}\b",

        rf"{subject}can be obtained by contacting {AUTHOR}\b",

        # Controlled access and restrictive agreements.
        rf"{subject}(?:is|are) available (?:only )?"
        rf"(?:under controlled access|with (?:prior )?approval|"
        rf"under a restrictive data use agreement)\b",

        # Explicit approval requirements.
        rf"\baccess to (?:the )?{subject}"
        rf"(?:is restricted|requires approval)\b",

        # Statements made from the authors' perspective.
        rf"\b(?:we|the authors) will (?:share|provide) "
        rf"(?:the )?{subject}{REQUEST}\b",
    ]


# Identify research materials provided through supplementary resources.
POSITIVE_PATTERNS["open_materials"].extend([
    r"\b(?:is|are) (?:available|provided|included|presented|"
    r"described|reported) in (?:the )?supplementary materials?\b",

    r"\b(?:can|may) be found in (?:the )?supplementary materials?\b",

    r"\b(?:stimuli|questionnaires?|instruments?|protocols?|"
    r"vignettes?|categories|interview guides?)\b"
    r"[^.!?]{0,100}\b(?:available|provided|included|accessible)\b"
    r"[^.!?]{0,50}\b(?:supplementary materials?|appendix|OSF)\b",
])


# Identify five-character OSF identifiers despite formatting artifacts.
OSF_URL_PATTERN = re.compile(
    r"\bhttps?://\s*(?:www\.)?osf\.io\s*/\s*"
    r"([a-z0-9]{5})(?![\w-])",
    re.IGNORECASE | re.ASCII,
)

# Identify numbered supplementary file descriptions.
SUPPLEMENT_LABEL = r"S\d+\s+File\s*[.:]\s*"

SUPPLEMENT_CAPTION = re.compile(
    rf"((?<!\w){SUPPLEMENT_LABEL}[^.!?\n]+[.!?]?)",
    re.IGNORECASE,
)


# Identify supplementary research data.
POSITIVE_PATTERNS["open_data"].extend([
    rf"^{SUPPLEMENT_LABEL}"
    r"(?:synthetic|output|raw|processed|anonymi[sz]ed|"
    r"de-?identified|replication|experimental|underlying) "
    r"data(?: ?sets?)?\b",

    rf"^{SUPPLEMENT_LABEL}"
    r"(?:datasets?|data files?|interview transcripts?|"
    r"survey responses|observations)\b",
])


# Identify supplementary analysis code.
POSITIVE_PATTERNS["open_code"].extend([
    rf"^{SUPPLEMENT_LABEL}"
    r"(?:(?:R|Python|analysis|statistical|source|Stata) )?"
    r"(?:code|scripts?|syntax|do-files?|"
    r"computational notebooks?)\b",
])


# Identify supplementary research materials.
POSITIVE_PATTERNS["open_materials"].extend([
    rf"^{SUPPLEMENT_LABEL}"
    r"(?:study materials|experimental materials|(?:experimental )?stimuli|"
    r"questionnaires?|survey instruments?|interview guides?|"
    r"vignettes?|experimental protocols?|instructions)\b",
])


# Identify explicit restrictions on data sharing.
NEGATIVE_PATTERNS["open_data"].extend([
    r"\b(?:raw |original |underlying )?data\b"
    r"[^.!?]{0,100}\b(?:cannot|can not) be "
    r"(?:made (?:publicly )?available|shared|released)\b",
])