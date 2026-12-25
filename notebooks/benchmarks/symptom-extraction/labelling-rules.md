# Labelling rules

**English** | [Srpski](labelling-rules.sr.md)

[Back to the benchmark](README.md)

The rules by which the expected symptoms of both sets of cases are written.

1. **An expected symptom is a name from the SYMP ontology.** The patient's text is free and does not have to use it.
2. **Only what the text says is labelled**, without conclusions about a disease or a cause.
3. **The most specific name that the text supports is used** (place of the pain, kind of cough). The general name is
   not listed beside it.
4. **One complaint is one symptom.** The same tiredness is not expected under two names.
5. **The same statement gets the same label** in every case.
6. **A symptom is denied** also when the patient says that something is normal, for example *my temperature is normal*.
7. **An optional symptom** is correct but not required: SYMP has no name for it, or the text does not say it clearly.
   Extracting it neither raises nor lowers the score.

Where these rules left a choice, the instructions from the thesis (`prompts/thesis.md`) were followed.

## Scoring rules

One table of accepted wordings (`datasets/accepted-terms.json`) and the same rules are used for all texts and models.

1. **A finding is a symptom with its polarity.** *Fever, present* and *fever, denied* are different findings.
2. **An accepted wording has the same meaning** as the expected name, for example *pyrexia* for *fever*.
3. **Words of intensity are ignored** (*severe*, *splitting*), unless the expected name contains them.
4. **Text in brackets and a measured value are ignored**: *fever (39.2°C)* is *fever*.
5. **An added body part is ignored when the expected name has no place**: *paresthesia of fingers* is *paresthesia*.
   When it has one, the place must match: *edema* is not *leg swelling*.
6. **A separate symptom of SYMP is not accepted for another one**, unless it means the same.
7. **An answer that cannot be read** counts as an answer without symptoms.

Rules 4 to 6 and 116 wordings were added on 25 December 2026, when the results on the model selection set were known
and before any model was run on the final evaluation set. The author approved them from a list without model names; the
AI assistant that proposed them had seen the errors of the chosen model.
