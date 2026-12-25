# Sample rules for the test suite

Snapshot date: 2001-01-01

Everything below is invented. It quotes the made-up texts in tests/fixtures/sources.

## Known official items
- Known [S2]: "Notification No. 7 of the sample year"

## R1. Sample window

### R1.1 Closing day
- Statement: The sample window closes on a stated day.
- Value: closing_day = the 7th day of Smarch
- Quote [S1 | sample page, line 2]: "The sample window closes on the 7th day of Smarch in the year of the test; forms received after that day are not taken up by the sample office."
- Note: Invented for the tests.

## R2. Sample fee

### R2.1 Fee and period
- Statement: The sample fee is a fixed amount for each form.
- Value: fee = 1234 (one thousand two hundred and thirty-four rupees)
- Value: period = 3 months
- Quote [S2 | sample news, item 2]: "The fee in the sample is 1,234 rupees (one thousand two hundred and thirty-four rupees) for each "form", payable within three months of the sample order."

## R3. Sample wording that moved

### R3.1 Reworded passage
- Statement: This quote differs from the text by a few words.
- Quote [S1 | sample page, line 2]: "The sample window closes on the 9th day of Smarch in the year of the test; forms received after that day are returned by the sample office."

### R3.2 Passage that is nowhere
- Statement: This quote is not in the text at all.
- Quote [S1 | nowhere]: "Purple elephants dance on the ceiling of the forty second floor every single Tuesday."

## R4. Sample missing document

### R4.1 Only source is missing
- Statement: The only document for this rule was not fetched.
- Quote [S3 | sample section]: "This sentence sits in a document that the sample run did not fetch at all."

### R4.2 One source read, one missing
- Statement: One document was read and one was not.
- Quote [S1 | sample page, line 1]: "Sample portal page used by the test suite."
- Quote [S3 | sample section]: "This sentence sits in a document that the sample run did not fetch at all."

## R5. Sample supplied copy

### R5.1 Copy from the person
- Statement: The certificate follows full payment in the sample.
- Quote [S4 | supplied copy]: "the sample certificate is issued after payment in full"
