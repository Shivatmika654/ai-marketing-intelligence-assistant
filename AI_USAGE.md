# AI Usage Documentation

## 1. AI Tools Used

AI tools were used during the development of the AI Marketing Intelligence Assistant.

- **ChatGPT:** Used for understanding requirements, debugging Python code, improving application functionality, preparing test cases, and generating SEO recommendation logic.
- **LLM Integration:** Used within the application to generate prioritized SEO recommendations based on audit results.

## 2. Two Cases Where AI Was Wrong or Gave Poor Output

### Case 1: SEO Recommendation Accuracy
AI initially suggested that the page title should contain 50–60 characters, while the application's defined validation criteria considered titles between 30 and 60 characters acceptable.

**How it was caught:** The recommendation was compared against the actual SEO analyzer rules.

**Resolution:** The recommendation wording was reviewed to make it consistent with the application's validation criteria.

### Case 2: Meta Description Recommendation
AI suggested further optimization of the meta description even though its length of 130 characters already passed the application's defined validation criteria.

**How it was caught:** The recommendation was compared with the actual meta description length and PASS status.

**Resolution:** The recommendation was treated as an optional improvement rather than a validation failure.

## 3. Task Completed and Checked Without AI

The SEO score calculation was implemented using Python rule-based logic.

The score is calculated using predefined weights for five SEO metrics:

- Title: 25 points
- Meta description: 25 points
- Internal links: 25 points
- Image alt text: 15 points
- Heading structure: 10 points

The calculation was checked using automated pytest test cases to ensure that the score was based on actual SEO results rather than AI-generated output.

## 4. Improvements With One Extra Day

If one additional day were available, I would focus on:

1. Improving crawler performance and handling more complex websites.
2. Adding more automated tests for API validation and error handling.
3. Improving AI recommendations with more specific and actionable suggestions.
4. Enhancing the dashboard's user experience and report presentation.
5. Testing the application against additional websites.

## 5. Conclusion

AI tools helped accelerate development, debugging, and recommendation generation. However, application logic, SEO scoring, and test results were checked against the implemented rules to maintain reliability.