
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, HttpUrl

from crawler import fetch_page
from seo_analyzer import analyze_seo, calculate_seo_score
from ai_recommendations import generate_recommendations

app = FastAPI(
    title="AI Marketing Intelligence Assistant",
    description="Website SEO Audit and AI Recommendations API",
    version="1.0.0"
)


class WebsiteRequest(BaseModel):
    url: HttpUrl


@app.get("/")
def home():
    return {
        "message": "AI Marketing Intelligence API is running"
    }


@app.post("/analyze")
def analyze_website(request: WebsiteRequest):
    try:
        website_url = str(request.url)

        page_data = fetch_page(website_url)
        if "error" in page_data: 
            raise HTTPException(
                status_code=502,
                detail=f"Unable to access website: {page_data['error']}"
            )

        seo_results = analyze_seo(page_data)

        score_results = calculate_seo_score(seo_results)

        recommendations = generate_recommendations(
            seo_results
        )

        return {
            "website": website_url,
            "seo_score": score_results,
            "audit_results": seo_results,
            "ai_recommendations": recommendations
        }

    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
