# Design and limitations

The experiment models mundane public-service notices (water, libraries, waste and community centres) in fictional exercise periods. Each pair contains source attribution, service, status and text. Sources are fictional and do not imply independent corroboration.

Jaccard similarity is the size of the intersection divided by the size of the union of casefolded word sets; empty sets return zero. A different period or service is unrelated. A different status requires review. The threshold determines which matching-status pairs are possible duplicates. The interface preserves both reports for a reviewer.

The experiment has no external runtime dependencies, accounts, network feeds or personal data. Future evaluation should use independently authored, permissioned civil-service documents with adjudicated labels and separate source/template splits. Calibrate confidence only after obtaining suitable evidence. A similarity score is not a calibrated probability.

The prototype is educational and offline. It is not an emergency warning or threat prediction service.
