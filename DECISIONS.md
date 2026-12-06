# Project Decisions and Assumptions

## 1. Assumptions

1. The application audits publicly accessible websites.
2. The crawler analyzes the pages and links it can successfully access.
3. SEO title tags are considered valid when their length is between 30 and 60 characters.
4. Meta descriptions are considered valid when their length is between 70 and 160 characters.
5. A page should contain exactly one H1 heading.
6. Images should have meaningful alt text for accessibility and SEO.
7. The overall SEO score is calculated using predefined weights rather than AI-generated scores.
8. AI-generated recommendations are intended to support marketers and should be reviewed before implementation.

## 2. Ambiguities and Resolutions

| Ambiguity | Resolution |
|---|---|
| Which SEO metrics should be analyzed? | Selected five metrics: title, meta description, internal links, image alt text, and heading structure. |
| How should the SEO score be calculated? | Used a rule-based scoring system with a maximum score of 100. |
| Should AI calculate the SEO score? | No. The score is calculated by the SEO analyzer, while AI generates recommendations. |
| What should happen when a website cannot be accessed? | The application should return a clear error instead of producing misleading results. |
| How should recommendations be prioritized? | Recommendations are categorized by priority: High, Medium, and Low. |

## 3. Three Decisions to Revisit

### Decision 1: SEO Scoring Weights
The current scoring system uses fixed weights for five SEO metrics. In the future, these weights could be reviewed based on SEO best practices and different website types.

### Decision 2: Website Crawling
The current crawler has limitations when handling large websites and complex JavaScript-based pages. A more advanced crawling system could be implemented to improve coverage.

### Decision 3: AI Recommendations
The current AI recommendations depend on the quality of the LLM output. Future improvements could include more context-aware recommendations, stronger validation, and more specific suggestions.

## 4. Conclusion

These decisions helped define the project's scope, implementation approach, and evaluation criteria. Revisiting them could improve the application's accuracy, scalability, and usefulness.