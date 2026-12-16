"""Shared typed question for the laya intent demo.

Three intents:

  reporting  the user is asking a reporting question -- about a report or
             reporting output: its status, contents, data, metrics, or exports.
  ticket     the user wants a ticket, case, or change request created -- they
             use ask-to-track wording: log it, raise it, file it, open it,
             create a ticket, give me a tracking number.
  edge       the user states a problem, error, or defect but does NOT ask for
             anything to be logged or tracked. No tracking language at all --
             the correct triage call depends on policy, which is why it is
             a genuine gray zone the model gets wrong sometimes.

`choice` questions with a `criteria` map are laya's core primitive: the keys are
the legal answers, the values are read by the encoder and steer the decision.
Adding `edge` is the whole customization story in one sentence: the criteria
map is the contract -- change the keys and you change what the model may answer.
"""

QUESTIONS = {
    "intent": {
        "type": "choice",
        "instructions": "What is the user trying to do here?",
        "criteria": {
            "reporting": ("asking a question about a report or reporting output: report status, "
                          "when it will be ready, its contents, the data or metrics in it, "
                          "how to read it, or where to find its numbers"),
            "ticket": ("a request to create or open a ticket, case, or change request with "
                       "tracking: ask to log it, raise it, file it, open it, create a ticket, "
                       "or otherwise get it assigned and tracked"),
            "edge": ("states a problem, error, or complaint but asks for nothing to be logged "
                     "or tracked -- no ticket, no case, no request for a tracking number"),
        },
    },
}

CLASSES = ["reporting", "ticket", "edge"]
